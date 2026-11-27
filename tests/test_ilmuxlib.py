import ilmuxlib,shutil,sys
def test_framed():
    region = ilmuxlib.set_primary_region(ilmuxlib.Region(5,ilmuxlib.DefaultFramer()))
    assert region.height == 5
    size = shutil.get_terminal_size()
    assert region.width == size.columns
    assert len(region.buffer) == size.columns*5
    region.writeStr(0,0,"baller","31")
    region.drawBuffer()
    # print(region.buffer)
    assert region.getLn(0,colored=False).startswith("baller")
def test_unframed():
    region = ilmuxlib.set_primary_region(ilmuxlib.Region(5,None))
    assert region.height == 5
    size = shutil.get_terminal_size()
    assert region.width == size.columns
    assert len(region.buffer) == size.columns*5
    region.writeStr(0,0,"baller","31")
    region.drawBuffer()
    # print(region.buffer)
    assert region.getLn(0,colored=False).startswith("baller")

if __name__ == "__main__":
    eval("test_" + sys.argv[1] + "()")