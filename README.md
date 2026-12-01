# name-stats

How popular is a first name in the US, and is it going up or down? This prints a few lines about any name, from the same Social Security baby name records used in the Stat Snacks video about the name Alexa.

## Running it

Needs Python 3 and nothing else.

1. Download names.zip (the national data) from https://www.ssa.gov/oact/babynames/limits.html
2. Put it in this folder, no need to unzip it
3. Run it with a name:

```
python name_stats.py Alexa
python name_stats.py Jordan F
```

The second part is F or M. Leave it out and it goes with whichever is more common for that name.

## What it prints

```
Alexa (girls), US Social Security records 1880-2025

In 2025: 243 babies, ranked 1,029
Most popular in 2015: ranked 32 with 6,053 babies
First on record: 1916
Last 10 years: 96% less popular (6,053 babies in 2015, 243 in 2025)
Last 5 years: 81% less popular (1,285 babies in 2020, 243 in 2025)
That's about 28% down a year.
Alexa is getting less popular, and fast.
```

## How the numbers work

- Ranks are counted the way the SSA counts them: 1 plus the number of names more babies got that year, with girls and boys ranked separately.
- "More popular" and "less popular" go by the name's share of all the babies of that sex that year. US births have been dropping since 2007, so going by raw counts would make nearly every name look like it's falling.
- The "a year" figure is the average yearly change over the last 5 years, and the last line goes off that. Over 10% a year counts as fast, and anything within 2% either way is holding steady.
- A name only shows up in a year if at least 5 babies of one sex got it, so rare names have gaps.

## Data

US Social Security Administration, national baby names, 1880 to 2025. Public domain.
