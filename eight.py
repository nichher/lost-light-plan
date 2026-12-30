"""eight.py : a survivor within 45 arcsec of one of the eight stars whose ready-made brightness lists we downloaded (DISCLOSURE.md, point 1) cannot count for 'found'; it stays in the limit.
Both places of the survivor, one on each plate, against the place of each star on the date of that plate. counts(places, dates): dates = mid-exposure Julian dates of the two plates. Used by later.py, step extra"""
import math

ARCSEC_PER_RAD = 206264.80624709636  # 180*3600/pi
EIGHT_STAR_LIMIT_ARCSEC = 45.0

def _unit_place(p):
    if len(p) != 3 or any(not math.isfinite(x) for x in p):
        raise ValueError('place must be 3 finite numbers')
    n = math.sqrt(sum(x * x for x in p))
    if abs(n - 1.0) > 1e-6:
        raise ValueError('place must be a unit vector')
    return tuple(x / n for x in p)

def separation_arcsec(a, b):
    a, b = _unit_place(a), _unit_place(b)
    cx = a[1] * b[2] - a[2] * b[1]
    cy = a[2] * b[0] - a[0] * b[2]
    cz = a[0] * b[1] - a[1] * b[0]
    return math.atan2(math.sqrt(cx * cx + cy * cy + cz * cz),
                      sum(x * y for x, y in zip(a, b))) * ARCSEC_PER_RAD

def eight_star_nearest(survivor_places, stars):
    """survivor_places: the survivor's two places, one on each plate (unit
    vectors). stars: exactly the eight lists' stars, each (name, places)
    with places[i] the star's place carried to plate i+1's epoch.
    Returns (nearest separation in arcsec, star name, plate number)."""
    if len(survivor_places) != 2:
        raise ValueError('survivor must have exactly two places')
    if len(stars) != 8:
        raise ValueError('exactly eight stars required, got %d' % len(stars))
    best = None
    for name, places in stars:
        if len(places) != 2:
            raise ValueError('each star needs a place at each plate epoch: ' + str(name))
        for i in (0, 1):
            d = separation_arcsec(survivor_places[i], places[i])
            if best is None or d < best[0]:
                best = (d, name, i + 1)
    return best

def counts_for_found(survivor_places, stars):
    """(True/False, line to print with the survivor). A survivor at exactly
    45 arcsec or nearer, from either place, to any of the eight stars does
    not count for "found" and stays in the limit."""
    d, name, plate = eight_star_nearest(survivor_places, stars)
    return d > EIGHT_STAR_LIMIT_ARCSEC, \
        'nearest of eight: %s plate %d %.3f arcsec' % (name, plate, d)

# name, RA, Dec in degrees, year of that place, proper motion in milliarcsec a year (RA times cos Dec, Dec). Targets: Gaia; comparison stars: ATLAS-REFCAT2, as in DISCLOSURE.md
STARS = (
    ('Wolf 28', 12.296568216515572, 5.376933650347778, 2015.5, 1231.399465, -2711.882504),
    ('BD+20 2465', 154.8988876366105, 19.869816031620694, 2015.5, -498.62036, -43.427669),
    ('ATLAS 718316912', 12.168256, 5.52088, 2000.0, 10.4, -19.0),
    ('ATLAS 718316911', 12.15285, 5.521551, 2000.0, 41.0, -12.0),
    ('ATLAS 717498865', 12.277, 5.292192, 2000.0, -6.7, -23.5),
    ('ATLAS 718222022', 12.382669, 5.400799, 2000.0, 7.9, -3.9),
    ('ATLAS 718876398', 12.202983, 5.534817, 2000.0, 29.3, -39.7),
    ('ATLAS 796764679', 154.901405, 19.895001, 2000.0, -7.8, -24.7))

def star_place(star, jd):
    """unit vector of a star on a Julian date, moved in a straight line"""
    _, ra, de, year, pa, pd = star
    if isinstance(jd, bool) or not math.isfinite(jd) or not 2400000 < jd < 2470000:
        raise ValueError('plate date missing or impossible')
    t = 2000 + (jd - 2451545.0) / 365.25 - year
    a, d = math.radians(ra), math.radians(de)
    x = (math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d))
    e = (-math.sin(a), math.cos(a), 0.0)
    n = (-math.sin(d) * math.cos(a), -math.sin(d) * math.sin(a), math.cos(d))
    k = t / 1000 / ARCSEC_PER_RAD
    v = [x[i] + k * (pa * e[i] + pd * n[i]) for i in range(3)]
    r = math.sqrt(sum(c * c for c in v))
    return tuple(c / r for c in v)

def counts(places, dates):
    if len(dates) != 2:
        raise ValueError('two plate dates are needed')
    return counts_for_found([tuple(float(x) for x in p) for p in places],
                            [(s[0], [star_place(s, float(j)) for j in dates]) for s in STARS])
