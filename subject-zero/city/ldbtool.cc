// ldbtool write <db> <records-file> : [u32 klen][u32 vlen][key][val]* sorted or not | dump <db> [max]: prints keys | get all: dumpall <db> <out>
#include "leveldb/db.h"
#include "leveldb/write_batch.h"
#include "leveldb/zlib_compressor.h"
#include "leveldb/filter_policy.h"
#include "leveldb/cache.h"
#include "leveldb/env.h"
#include <cstdio>
#include <string>
#include <vector>
#include <cstdint>
using namespace leveldb;
struct NullLog : public Logger { void Logv(const char*, va_list) override {} };
int main(int c, char** v) {
  Options o; o.create_if_missing = true; o.filter_policy = NewBloomFilterPolicy(10); o.block_cache = NewLRUCache(64 << 20); o.write_buffer_size = 64 << 20; o.info_log = new NullLog(); o.compressors[0] = new ZlibCompressorRaw(c > 4 ? atoi(v[4]) : 9); o.compressors[1] = new ZlibCompressor(); o.block_size = 163840;
  DB* db; Status s = DB::Open(o, v[2], &db); if (!s.ok()) { fprintf(stderr, "%s\n", s.ToString().c_str()); return 1; } std::string m = v[1];
  if (m == "write") { FILE* f = fopen(v[3], "rb"); uint32_t h[2]; WriteBatch b; size_t n = 0, sz = 0; std::string k, x; WriteOptions w; while (fread(h, 4, 2, f) == 2) { k.resize(h[0]); x.resize(h[1]); if (h[0]) fread(&k[0], 1, h[0], f); if (h[1]) fread(&x[0], 1, h[1], f); b.Put(k, x); sz += x.size(); n++; if (sz > (8 << 20)) { s = db->Write(w, &b); if (!s.ok()) return 2; b.Clear(); sz = 0; } } db->Write(w, &b); fclose(f); db->CompactRange(nullptr, nullptr); printf("%zu records\n", n); }
  else { FILE* f = fopen(v[3], "wb"); ReadOptions r; auto* i = db->NewIterator(r); size_t n = 0; for (i->SeekToFirst(); i->Valid(); i->Next()) { uint32_t h[2] = { (uint32_t)i->key().size(), (uint32_t)i->value().size() }; fwrite(h, 4, 2, f); fwrite(i->key().data(), 1, h[0], f); fwrite(i->value().data(), 1, h[1], f); n++; } delete i; fclose(f); printf("%zu records\n", n); }
  delete db; return 0; }
