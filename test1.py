import pyeda

print(pyeda.__version__)
from pyeda.boolalg.bdd import bddvar

x = bddvar("x")
y = bddvar("y")

r = x & ~y

print(type(r))
print(dir(r))
