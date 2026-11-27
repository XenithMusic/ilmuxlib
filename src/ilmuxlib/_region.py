import ilmuxlib.output as _o
from ilmuxlib.exceptions import invariantAssert
from ilmuxlib.ansi import *
import shutil as _sh

Cell = tuple[str,str]
"""
A tuple of two strings.

Cell[0] is the character that will be rendered.

The character will be rendered as f"\033[{Cell[1]}m{Cell[0]}\033[0m"

The following is information about tuples, if you don't know what those are.

---
"""

class Framer:
    def frame(self,fromtop:int,frombottom:int,fromleft:int,fromright:int) -> Cell:
        """
        Calculates the border.

        Arguments:
            from(DIRECTION) (int)
                How many characters from the (DIRECTION) side the cell in question is.
                

        Return Value:
            Cell representing the border. (Cell = tuple[str,str]; see more @Cell)
        """
        raise NotImplementedError
class DefaultFramer(Framer):
    def __init__(self):
        pass
    def frame(self, fromtop, frombottom, fromleft, fromright):
        color = "90"
        if fromleft == 0:
            if fromtop == 0:
                return ("╔",color)
            elif frombottom == 0:
                return ("╚",color)
            else:
                return ("║",color)
        elif fromright == 0:
            if fromtop == 0:
                return ("╗",color)
            elif frombottom == 0:
                return ("╝",color)
            else:
                return ("║",color)
        elif fromtop == 0:
            return ("═",color)
        elif frombottom == 0:
            return ("═",color)
        return None
class Region:
    """
    Regions contain the buffer to be drawn on screen.
    Alternatively, they may contain more regions.

    Invariants:
    - height >= 1
    - not present or width >= 1
    - height*width == len(buffer)
    - not present or max(len(x) for x in buffer) == 2
    - not present or max(len(x[0]) for x in buffer) == 1
    - not present or all((x[1]).startswith("\033") for x in buffer)

    Errors:
    - InvariantError: An invariant was violated.
    - ValueError: Internal error.
    """
    height:int = -1
    """The height of the buffer."""
    width:int = -1
    """The width of the buffer. Not intended to be read."""
    buffer:list[tuple[str,str]] = []
    """The buffer itself. Not intended to be directly accessed. Please use Region's functions instead."""
    present:bool = False
    """Whether or not the width has been set."""
    framer:Framer = None
    """The Framer instance used to create frames for this region."""
    hsplit:bool = False
    """If True, splits will be arranged horizontally."""
    subs:list = []
    """A list of the splits"""
    offx:int = 0
    offy:int = 0
    widthfactor:float = 1
    widthfloor:bool = False
    def __init__(self,height=-1,frame:str|Framer=None,subframes:list=[],offx:int=0,offy:int=0,widthfactor:float=1,widthfloor:bool=False):
        self.height = height
        self.width = 0
        self.update_buffer()
        self.check_invariants()
        self.framer = frame
        self.subs = subframes
        self.offx = offx
        self.offy = offy
        self.widthfactor = widthfactor
        self.widthfloor = widthfloor
    def check_invariants(self):
        invariantAssert(self.height >= 1)
        invariantAssert(not self.present or self.width >= 1)
        invariantAssert(self.height*self.width == len(self.buffer))
        invariantAssert(not self.present or max(len(x) for x in self.buffer) == 2)
        invariantAssert(not self.present or max(len(x[0]) for x in self.buffer) == 1)
        invariantAssert(not self.present or all((x[1]).startswith("\033") or x[1] == "" for x in self.buffer))
    def update_buffer(self):
        self.buffer = [(" ","")]*(self.height*self.width)
    def p2i(self,pos): # converts tuple(x,y) coordinates to an index
        return self.p2i(*pos)
    def p2i(self,x,y): # converts x,y coordinates to an index
        return x*self.height + y
    def i2p(self,i): # converts an index to tuple(x,y) coordinates
        return i//self.height,i%self.height
    def drawBuffer(self):
        # print(_o.out is _o.sys.stdout)
        cpl(self.height)
        for y in range(self.height):
            ln = self.getLn(y,True,True)
            write(" "*self.offx,ln[:-self.offx])
            # print(self.getLn(y))
            cnl()
    def fmtCh(self,cell):
        return f"\033[{cell[1]}m{cell[0]}\033[0m"
    def getCh(self,x:int,y:int,colored=False,frame=False):
        """
        Gets the character at a cell, colored or uncolored, with or without the frame.

        Arguments:
            x (int)
                Which column to get the character from.
            y (int)
                Which row to get the character from.
            colored (bool)
                Whether or not colors should be added.
                Default = False
            frame (bool)
                If False, the frame is automatically stripped from the output.
                Default = False
        
        Return Value:
            Cell
        
        Errors:
        - IndexError: The X or Y argument is out of the allowable range.
        - InvariantError: An invariant was violated.
            
        """
        self.check_invariants()
        if frame == False and self.framer:
            x += 1
            y += 1
        if self.framer and frame:
            frame = self.framer.frame(y,self.height-y-1,x,self.width-x-1)
            if frame: return self.fmtCh(frame)
        if x >= self.width or y >= self.height:
            raise IndexError("getCh out of range")
        item = self.buffer[self.p2i(x,y)]
        if not colored: return item[0]
        return self.fmtCh(item)
    def getLn(self,y,colored=False,frame=False):
        """
        Gets the line at a row.

        Arguments:
            y (int)
                Which row to get.
            colored (bool)
                Whether or not colors should be added.
                Default = False
            frame (bool)
                If False, the frame is automatically stripped from the output.
                Default = False
        """
        return "".join([self.getCh(x,y,colored,frame) for x in range(self.width - (2 if (not frame) and self.framer else 0))])
    def writeCh(self,x,y,ch,color="",flush=False):
        """
        Writes a character to the screen.
        If `flush == true`, the region will also be redrawn.

        Return Value:
            (x,y): The position of the written character.
                   This **will** be offset by the frame.
        Errors:
        - IndexError: character is out of bounds.
        """
        ex = x
        ey = y
        ew = self.width
        eh = self.height
        if self.framer:
            ex += 1
            ey += 1
            ew -= 2
            eh -= 2
        while ex >= ew:
            ex -= ew
            x -= ew
            y += 1
        if ey >= eh: raise IndexError("character out of bounds")
        self.buffer[self.p2i(ex,ey)] = (ch,color)
        if flush: self.drawBuffer()
        return x,y
    def writeStr(self,x,y,str,color="",flush=False):
        """
        Writes a string to the screen.
        If `flush == true`, the region will also be redrawn.
        
        Return Values:
            (x,y): The position of the last character written."""
        try:
            for i,ch in enumerate(list(str)):
                x,y = self.writeCh(x,y,ch,color,flush=False)
                x += 1
            if flush: self.drawBuffer()
            return x,y
        except IndexError:
            raise IndexError("string goes out of bounds")

active = None
reserved_space = 0

def update_region_buffer(region:Region):
    size = _sh.get_terminal_size()
    region.width = size.columns
    region.update_buffer()

def set_primary_region(region:Region):
    global reserved_space,active
    """
    Changes which region is used for rendering.
    If there is not enough reserved space, this will automatically pad with newlines to match the new region's height.
    This will NOT remove reserved space made by larger regions. It is recommended all of your regions are the same size.

    Arguments:
        region (Region)
            The region that will become the new primary region.

    Errors:
        TypeError: `region` is not a Region.
        AssertionError: Internal error.

    Return Value:
        Returns the new region for chaining.
    """
    if not isinstance(region,Region):
        raise TypeError("region is not Region")
    active = region
    while reserved_space < active.height:
        print("",file=_o.out)
        reserved_space += 1
    update_region_buffer(active)
    assert active == region
    return active