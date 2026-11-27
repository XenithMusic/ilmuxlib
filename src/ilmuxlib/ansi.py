import ilmuxlib.output
CSI = "\033["
def write(*args):
    return print(*args,sep="",end="",file=ilmuxlib.output.out,flush=True)
def scp():
    write(CSI,"s")
def rcp():
    write(CSI,"u")
def cuu(up):
    write(CSI,up,"A")
def cud(down):
    write(CSI,down,"B")
def cuf(fore):
    write(CSI,fore,"C")
def cub(back):
    write(CSI,back,"D")
def cnl(n=1):
    write(CSI,n,"E\r")
def cpl(n=1):
    write(CSI,n,"F\r")