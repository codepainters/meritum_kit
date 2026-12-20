from build123d import *


def main():
    hole_locs = HexLocations(1.75, 31, 45)
    hole = Circle(1.8 / 2)

    p_sketch = Plane.XY * Rectangle(98, 165, align=(Align.CENTER, Align.CENTER))
    for x in range(10):
        p_sketch -= [l * hole for l in hole_locs]

    p = extrude(p_sketch, amount=0.5)
    export_step(p, "grill.step")



if __name__ == "__main__":
    main()
