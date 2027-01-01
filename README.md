# Great Circle Calculator

 This is a collection of equations and formulas that I've been using across my many projects to compute various distances using great circle calculations. The formulas here were adapted into python from [here](https://www.movable-type.co.uk/scripts/latlong.html) and [here](http://www.edwilliams.org/avform.htm).   
 
 Because I used these formulas and functions across several projects, I decided to upload this to PyPI for ease of keeping updated and distribution. Feel free to clone, fork, or modify the code as needed.  I believe there are more complete packages out there.  One example is [geodesy](https://github.com/chrisveness/geodesy).  

 Part of the goal of this package was to be readily inspectable and self-contained. There are no other dependencies required for this package to run.  
 
 Any questions, feel free to get in touch. Email and/or submit a bug report if you see any bugs.  
 
 ## How to install
 
Clone/download the package to your project or use `pip install great-circle-calculator` 

 * [PyPI](https://pypi.org/project/great-circle-calculator/)
 * [GitHub](https://github.com/seangrogan/great_circle_calculator)
 
 ## How to use
 
The convention of this package is for the spatial points to be represented as a tuple of length 2 with longitude being the first element and latitude being the second element, i.e. `(lon, lat)`. One should be able to pass a [Shapely](https://pypi.org/project/shapely/) [Point](https://shapely.readthedocs.io/en/stable/reference/shapely.Point.html) object if the point is in the form of `(lon, lat)` as well.

**NEW FOR 2.1** : functions that take a point or return a point now have the parameter `lat_lon`.  Set `lat_lon=True` to pass points in the form `(lat, lon)`.
 
 Here is an outline of the functions available to you. 
 
 ### Library `great_circle_calculator`
 
 Depending on my needs, I typically import this library as

```python
import great_circle_calculator as gcc
```

Although this convention does not need to be followed.  I will be using this convention in the samples below.  

The functions are 

 * [distance_between_points](#function-distance_between_points)
 * [bearing_at_p1](#function-bearing_at_p1)
 * [bearing_at_p2](#function-bearing_at_p2)
 * [midpoint](#function-midpoint)
 * [intermediate_point](#function-intermediate_point)
 * [point_given_start_and_bearing](#function-point_given_start_and_bearing)

#### Function `distance_between_points()`

Function 
```python
distance_between_points(
    p1: tuple | Point,
    p2: tuple | Point,
    unit: str = "meters",
    haversine: bool = True,  # False for law of cosines
    planet_radius: float | None = None,
    body: CelestialBody = EARTH,
    lat_lon: bool = False
)
```

Computes the distance between two points, in the unit given by the 'unit' parameter. 

Uses the **haversine** formula unless `haversine=False`, in which case the (typically faster, less precise for short distances) law of cosines is used. 

`p1`: tuple point of `(lon, lat)`. `p2`: tuple point of `(lon, lat)`.  **New for 2.1** Pass `lat_lon = True` to submit points as `(lat, lon)`. You can also pass a Shapely `Point` instead of a `tuple`.  

`unit`: unit of measurement. See [`gcc.eligible_units()`](#eligible_units).  You can also [submit your own units](#custom-units). Typically full spellings are acceptable (`'kilometers'` or `'miles'`), American or British spellings are tolerated (`'meters'` or `'metres'`). Typical abbreviations can be passed.  Upper and lower case are treated the same, so `'KM'` works, but `'Mm'` is millimeters and not megameters.  I made the executive decision that `'nm'` is nautical miles rather than nanometers, but you can [change that](#custom-units) if you need to. Also keep in mind that a nautical mile here is defined as the international nautical mile, not the number of minutes at the equator. 

`planet_radius`: optional custom sphere radius, expressed in `unit`. The radius is used as is and never converted, so the output will be in the same unit as the radius. **New for 2.1.1** `unit` still has to be a unit the package recognizes, otherwise a `ValueError` is thrown. Parameter `planet_radius` Overrides `body`.  Use this when you don't want to construct a `CelestialBody`. 

`body`: which CelestialBody's radius to use if 'planet_radius' isn't given. Defaults to `EARTH`; pass e.g. `gcc.MARS` to compute distances on Mars. This returns a float which is the distance between `p1` and `p2`, in 'unit'.

Example: 

```python
import great_circle_calculator as gcc

p1 = (-73.569494, 45.496181)
p2 = (-73.993531, 40.750655)

# Standard Calculation
d1 = gcc.distance_between_points(p1, p2)
print(d1) # 528797.1333940749

# Using Law of Cosines, small difference at this distance at far too many significant figures to matter
d2 = gcc.distance_between_points(p1, p2, haversine=False)
print(d2) # 528797.1333940765

# Using the nautical mile
d3 = gcc.distance_between_points(p1, p2, unit='nautical_miles')
print(d3) # 285.5276098240145

# What if the same points were on Ganymede?
d4 = gcc.distance_between_points(p1, p2, body=gcc.celestial_body.GANYMEDE)
print(d4) # 218632.0089583005
```

#### Function `bearing_at_p1()`

```python
bearing_at_p1(
        p1: tuple | Point,
        p2: tuple | Point,
        lat_lon: bool = False
) -> float:
```

Function  `bearing_at_p1(p1, p2)` computes the bearing (course, compass direction) at p1 given a destination of p2.  Use in conjunction with [`midpoint()`](#function-midpoint) and/or[`intermediate_point()`](#function-intermediate_point) to find the course along the route.  Use [`bearing_at_p2()`](#function-bearing_at_p2) to find the bearing at the endpoint, `p2`.  `p1` and `p2` are points (i.e. tuples, lists of length 2) in the form of (lon, lat). **New for 2.1** Pass `lat_lon = True` to submit points as `(lat, lon)`. You can also pass a Shapely `Point` instead of a `tuple`.

```python
import great_circle_calculator as gcc

p1 = (-73.596622, 45.503519)
p2 = (  2.294895, 48.858060)

b1 = gcc.bearing_at_p1(p1, p2)
print(b1) # 57.06... about East North East
``` 

#### Function `bearing_at_p2`

```python
bearing_at_p2(
        p1: tuple | Point,
        p2: tuple | Point,
        lat_lon: bool = False
) -> float:
```

Function  `bearing_at_p2(p1, p2)` computes the bearing (i.e. course) at p2 given a start of p1.

Keep in mind that `bearing_at_p2(p1, p2)` _does not_ show the direction of you standing at `p2` and facing `p1`, but rather as if you're traveling _from_ `p1` to `p2`, what direction would you be facing at `p2` **New for 2.1** Pass `lat_lon = True` to submit points as `(lat, lon)`. You can also pass a Shapely `Point` instead of a `tuple`.

```python
import great_circle_calculator as gcc

p1 = (-73.596622, 45.503519)
p2 = (  2.294895, 48.858060)

b2 = gcc.bearing_at_p2(p1, p2)
print(b2) # 116.61... about East South East
``` 


#### Function `midpoint()`

```python
midpoint(
        p1: tuple | Point,
        p2: tuple | Point,
        lat_lon: bool = False
) -> Point:
    
```

Function `midpoint(p1, p2)` is the half-way point along a great circle path between the two points.  `p1` and `p2` are points (i.e. tuples, lists of length 2, shapely points) in the form of (lon, lat) in decimal degrees. You can pass `lat_lon=True` to pass a point in the form of `lat, lon` For example, say 
```python
import great_circle_calculator as gcc

p1 = (-73.596622, 45.503519)
p2 = (  2.294895, 48.858060)

p3 = gcc.midpoint(p1, p2)
# We would expect
# distance_between_points(p1, p3) == distance_between_points(p2, p3)
# although considering floating point maths, these will be close but likely not equal

eps = pow(10, -6) # epsilon
assert abs(gcc.distance_between_points(p1, p3) - gcc.distance_between_points(p2, p3)) <= eps
print(abs(gcc.distance_between_points(p1, p3) - gcc.distance_between_points(p2, p3)) <= eps)
print(abs(gcc.distance_between_points(p1, p3) - gcc.distance_between_points(p2, p3)))
```

#### Function `intermediate_point()`

```python
intermediate_point(
        p1: tuple | Point,
        p2: tuple | Point,
        fraction: float = 0.5,
        lat_lon: bool = False
) -> Point
```

Function `intermediate_point(p1, p2, fraction=0.5)` an intermediate point along the course laid out by `p1` to `p2` given the fraction value of the  distance between p1 and p2.  `fraction` is the fraction of the distance between `p1` and `p2`, where 0 is `p1`, 0.5 is equivalent to [`midpoint()`](#function-midpoint), and 1 is `p2`. `0.15` is 15% the way between `p1` and `p2`

This can be used in conjunction with the `bearing_at_p1()` or `_p2()` function to get the course en route between p1 and p2.

```python
import great_circle_calculator as gcc

p1 = (-73.596622, 45.503519)
p2 = (2.294895, 48.858060)

point = gcc.intermediate_point(p1, p2, (1.0/3.0))
print(f"33.3% of the way: {point}\n")

print(f"{'Leg':>3}  {'Bearing':>8}  {'Distance':>9}")
print("-" * 24)

for leg in range(11):
    p3 = gcc.intermediate_point(p1, p2, leg / 10)
    bearing = gcc.bearing_at_p1(p3, p2)
    distance = gcc.distance_between_points(p1, p3, unit="nmi")
    print(f"{leg:>3}  {bearing:>7.2f}°  {distance:>6.0f} NMi")
```

#### Function `point_given_start_and_bearing()`

```python
point_given_start_and_bearing(
    p1: tuple | Point,
    course: float,
    distance: float,
    unit: str = "meters",
    planet_radius: float | None = None,
    body: CelestialBody = EARTH,
    lat_lon: bool = False
) -> Point
```

Function `point_given_start_and_bearing()` is given a start point `p1`, initial bearing `course`, and distance `distance`, this will calculate the destination point bearing travelling along a (shortest distance) great circle arc.  `unit` is a unit of measurement that can be accessed by [`gcc.eligible_units()`](#eligible_units), default is `'meters'`.

```python
import great_circle_calculator as gcc
p1 = (-73.596622, 45.503519)
d = 100
bearings = [180, 270, 0, 90]

p_last = p1
print(p1)
for bearing in bearings:
    p_next = gcc.point_given_start_and_bearing(p_last, bearing, d, unit="km")
    print(f"{p_next}")
    p_last = p_next
print()
print(gcc.distance_between_points(p1, p_next), "m")
```

#### Custom units

As of 2.0.0, `unit` is no longer limited to a fixed list. `great_circle_calculator.eligible_units()` returns the currently-registered unit names (a decent default set is built in: meters, kilometers, centimeters, millimeters, miles, feet, inches, yards, nautical_miles, fathoms, furlongs). Add your own with `register_unit`. The number you give is how many of your unit fit in one meter, so a unit that is 0.3 meters long is `1 / 0.3` and not `0.3`:

```python
import great_circle_calculator as gcc

gcc.register_unit('shufflin_step', 12) # 12 shufflin steps in a meter
p1 = (-73.569841, 45.496547)
p2 = (-73.993824, 40.750455)
gcc.distance_between_points(p1, p2) # 528859.6484...
gcc.distance_between_points(p1, p2, unit='shufflin_step') # 6346315.7810...
```

You can also give your unit some aliases. **New for 2.1.1** Use `unit_aliases` to see the aliases of any unit:

```python
import great_circle_calculator as gcc

gcc.register_unit('metric_foot', 1 / 0.3, aliases=('metric_feet',))
print(gcc.unit_aliases('metric_foot')) # ['metric_feet']
```

If a name or alias is already taken, a `ValueError` is thrown and nothing is registered. Pass `overwrite=True` if you do want to replace it. For example, if you need `'nm'` to be nanometers:

```python
import great_circle_calculator as gcc

gcc.register_unit('nanometers', 1e9, aliases=('nanometre', 'nm'), overwrite=True)
p1 = (-73.569841, 45.496547)
p2 = (-73.993824, 40.750455)
gcc.distance_between_points(p1, p2, unit='nm') # now in nanometers
gcc.distance_between_points(p1, p2, unit='nmi') # 285.5613... still in nautical miles
```

A few things to keep in mind:

 * An alias can't be the main name of another unit (e.g. `'meters'`), even with `overwrite=True`.
 * The number of units per meter must be positive and finite, and names and aliases can't be empty.
 
#### Other planetary bodies

`distance_between_points` and `point_given_start_and_bearing` accept a `body` parameter (default `EARTH`) so you can run the same great-circle math on other spheres. `SOL`, `MERCURY`, `VENUS`, `MOON`, `MARS`, `JUPITER`, `GANYMEDE`, `SATURN`, `URANUS`, and `NEPTUNE` are also predefined, or build your own `CelestialBody`:

```python
import great_circle_calculator as gcc

gcc.distance_between_points(p1, p2, unit='kilometers', body=gcc.MARS)

ceres = gcc.CelestialBody('Ceres', radius_meters=470_000)
gcc.distance_between_points(p1, p2, unit='kilometers', body=ceres)
```

For a quick one-off sphere without building a `CelestialBody`, pass `planet_radius=` directly (interpreted in `unit`, and it takes priority over `body` if both are given):

```python
gcc.distance_between_points(p1, p2, planet_radius=1000)
```

`midpoint()` and `intermediate_point()` are calculated without the need for knowing which planet you're on.

 ### Library `compass`
 
 This library was created to let me call, say `Compass.east` so I can get 90deg.  I thought it helped with code readability at first, kept it because it might be useful...   
 
 It has two classes called `CompassSimple` and `CompassComplex`.  `CompassComplex` is still in the todo list, but it contains more information about each compass point.  
 
 To see the eligible points, see [here](https://en.wikipedia.org/wiki/Points_of_the_compass#32_compass_points).  Simply use the terms in "Compass point", use lower case and underscores where there are spaces or dashes.  Alternatively you may use the "Abbreviation" with the appropriate case to call the same value.  
 
 To use `CompassSimple`:
 
 ```python
from great_circle_calculator.compass import CompassSimple as compass

print(compass.east)  # prints 90
print(compass.north)  # prints 0
print(compass.northwest_by_north)  # prints 326.250
print(compass.SEbE)  # Southeast by east, prints 123.750
print(compass.SWbS == compass.southwest_by_south)  # prints True
```

  
 ### Library `_constants`
 
 This was created for two purposes:
 
 1) To easily store the radius of the earth in various units

 2) To have thin wrappers for the trig functions in particular for the arcsin and arccos which have domain limits of -1 to 1, and due to floating point errors, numbers can occasionally be outside those domain limits and I didn't want the code crashing about this.

   To see the available units, call `gcc.eligible_units()` and a list of the units that are available will be given. 
 
 ###### `eligible_units`
 
 To see the available units, call `gcc.eligible_units()` and a list of the units that are available will be given. 

 `eligible_units` only gives the main name of each unit. By default, the units also have common aliases and some alternate spellings, which you can see with `gcc.unit_aliases('meters')`.  

| Unit | Factor | Aliases |
| --- | --- | --- |
| meters | 1.0 | m, meter, metre, metres |
| kilometers | 1/1000 | km, kilometer, kilometre, kilometres |
| centimeters | 100.0 | cm, centimeter, centimetre, centimetres |
| millimeters | 1000.0 | mm, millimeter, millimetre, millimetres |
| miles | 1/1609.344 | mi, mile |
| feet | 1/0.3048 | ft, foot |
| inches | 1/0.0254 | in, inch |
| yards | 1/0.9144 | yd, yard |
| nautical_miles | 1/1852 | nautical_mile, nauticalmile, nm, nmi |
| fathoms | 1/1.8288 | ftm, fathom |
| furlongs | 1/201.168 | furlong |

Please note, the nautical mile unit is an international nautical mile. 

*Factor* is what is multiplied to the meter distance to get the alternative unit.  
 
 ### Libraries  `__conversion` and `__error_checking`
 
Private libraries that convert (`__conversion.py`) values between radians and degrees as the default option for python's math package is radians.  
 
The error checking library (`__error_checking.py`) is used to ensure that the points passed to through the code make sense in the project.  That is, it checks two things.  First, that the point passed to the function is a `tuple` or other Point of length 2. If this check fails, a `TypeError` is thrown.  

The second is that the information contained within the tuple matches the expected range of latitude and longitude. The first element of the `tuple` should be the longitude in the range of [-180, 180] and the second element is the latitude in the range of [-90, 90].  

If this check fails, but it appears that the user has "flipped" the elements of the point (i.e. (lat, lon) is provided), a `ValueError` is thrown with information indicating the belief you have flipped the elements of the coordinates.  If this is not true, `ValueError` is thrown with a different error message indicating the expected input.

Keep in mind that there is a lon-lat lat-lon flipper in the functions.  

 ## And finally...

 Package last updated January 2027.  Readme last updated January 1, 2027.  
 
 ## Change Log

 * 2.1.1 - Fixed custom units that might quietly change the built-in ones. If for some reason you wanted to use nanometers, `register_unit('nm', 1e9)` turned `nm` from nautical miles into nanometers without telling you. Now `register_unit` throws a `ValueError` if the name is already an alias, or if an alias is already the name of another unit, and a rejected unit doesn't leave anything behind. **If your code registers a unit using a built-in alias as its name, you will now need `overwrite=True`.** \
 * Some other unit clean ups:
   * `feet`, `inches`, and `yards` now use exact factors rather than rounded ones. Results in these units will change very slightly, at most about 3 parts per million (for yards).
   * `register_unit` also rejects `nan`, `inf`, and empty names or aliases.
   * An unrecognized `unit` now throws a `ValueError` even if `planet_radius` is given.
   * `unit_aliases` can now be used directly from the package.
 * 2.1.0 - functions that take a point or return a point now have the parameter `lat_lon`.  Set `lat_lon=True` to pass points in the form `(lat, lon)`. Points that are passed with this `lat_lon=True` will also return their results as `(lat, lon)`
 * 2.0.0 - Big version bump and I wanted to add a bunch of things I wanted to a few years ago plus some other things I've learned since then.  The big thing was allowing custom units and custom radii into the formulas. I corrected a few typos here and there and added some type hints.  I also added units are no longer a fixed list: `register_unit(name, units_per_meter)` lets you add any distance unit, and `eligible_units()` now reflects whatever's registered. Added a `CelestialBody` class plus predefined `EARTH`, `MOON`, `MARS`, `VENUS`, `MERCURY` bodies so `distance_between_points` and `point_given_start_and_bearing` can compute on other planets via `body=`; a one-off custom sphere can also be supplied directly with `planet_radius=`. `intermediate_point` was refactored to compute the central angle directly instead of going through `distance_between_points`/Earth's radius, so it's now body-agnostic by construction. Added type hints throughout (`tuple[float, float]`, PEP 604 unions via `from __future__ import annotations`) targeting Python 3.9+.
 * 1.3.1 - Put in a line of code when computing the haversine distance to ensure that (due to floating point errors) may be above 1
 * 1.3.0 - Updated the code in the `__error_checking.py` file to, by default, throw errors rather than try to correct points. Also expanded the error messages here to be more clear.
 * 1.2.0 - If the user sends a point that is `decimal` data type, it will convert to a tuple of `float` types.  Updated the readme for clarity  
 * 1.1.0 - Changed `haversine=True` as the default for [`distance_between_points`](#function-distance_between_points) as it more accurately reflects the small distance calculation I am using in my projects.
 * 1.0.2 - squished an error in the intermediate function. The number of errors has been embarrassing. I hope you won't judge me too harshly.  
 * 1.0.1.post1 - includes a domain checker for `asin()` and `acos()` because rounding errors can cause the function to be out of range.
 * 1.0.post1 - I screwed up the numbering order, still new at this... please ignore.
 * 1.0.1 - Fixed an error in the [`point_given_start_and_bearing`](#function-point_given_start_and_bearing)
 * 1.0.0 - First Edition, initial commit, etc.