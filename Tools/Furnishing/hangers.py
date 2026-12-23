# Dimensions in metres in the unscaled parent frame. Shared with the cloth export.
def runners(side):
    xs=[.942,.995,1.055,1.109,1.172,1.228,1.279,1.337,1.394] if side==1 else [.942,1.001,1.053,1.115,1.169,1.226,1.286,1.338,1.394]
    return [(side*x,3.0202,-1.824) for x in xs]
pin_height=2.997546

