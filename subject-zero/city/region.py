import os
X0,Z0,X1,Z1=[int(v) for v in os.environ.get('REGION','-2432,-1408,2304,2432').split(',')]   # multiples of 128
NX,NZ=X1-X0,Z1-Z0
