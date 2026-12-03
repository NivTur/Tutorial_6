"""Parcel transit model for the web shop: how many days a parcel is on the road.

The carrier moves a standard parcel 150 km per day, and an express parcel 300 km per day.
A part of a day counts as a whole day, and a parcel always takes at least one day.
The total wait adds the warehouse's packing time (docs/notes.md).
"""
import argparse
import math
import sys

KM_PER_DAY = 150           # standard service, in km per day
EXPRESS_KM_PER_DAY = 300   # express service, in km per day
PACKING_DAYS = 2           # docs/notes.md: packing takes 2 days


def transit_days(distance_km, express=False):
    """Days from pick-up to the customer's door (distance in km)."""
    if distance_km <= 0:
        raise ValueError("the distance must be more than 0 km")
    speed = EXPRESS_KM_PER_DAY if express else KM_PER_DAY
    return max(1, math.ceil(distance_km / speed))


def total_wait_days(distance_km, express=False):
    """Days from the order to the customer's door: packing time plus transit."""
    return PACKING_DAYS + transit_days(distance_km, express)


def main():
    parser = argparse.ArgumentParser(description="Days in transit for a parcel.")
    parser.add_argument("--km", type=float, default=500.0, help="distance, in km")
    parser.add_argument("--express", action="store_true", help="use the express service")
    args = parser.parse_args()
    try:
        days = transit_days(args.km, args.express)
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    print(f"km = {args.km:g}")
    print(f"service = {'express' if args.express else 'standard'}")
    print(f"days = {days}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
