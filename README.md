# plant-bacteria-analysis

A small open-source Python tool for analyzing plant growth experiments where plants are treated with bacterial inoculants (for example PGPR strains) and compared against an untreated control.

أداة بايثون مفتوحة المصدر لتحليل تجارب نمو النباتات المعاملة بالبكتيريا ومقارنتها بمجموعة الشاهد (Control).

## What it does

Given a CSV with one row per plant, the tool:

1. Computes mean, standard deviation and sample size per treatment for every numeric trait (stem length, root length, leaf count, wet and dry weights, leaf dimensions).
2. Computes the percent change of each treatment relative to the control.
3. Draws a box plot per trait.
4. Runs a one-way ANOVA across treatments for each trait.

## Quick start


pip install -r requirements.txt

python analyze.py data/plants.csv --control Control --out results

Output is written to `results/`: `summary_by_treatment.csv`, `percent_change_vs_control.csv`, `anova.csv`, and one PNG per trait.

## Data format

Start from `data/plants_template.csv`. Required column: `treatment`. Any other numeric column (except `plant_id`, `plant_no`, `date`, `notes`) is analyzed automatically, so you can add or remove traits freely.

`data/initial_readings.csv` holds the first readings of one experiment transcribed from a handwritten sheet. Treatment names and dates are still to be filled in, and the values must be checked against the original paper sheet before use.

## Experiment context

Pepper plants, bacterial inoculation applied on two dates, 6 plants per treatment, with an untreated control. Results will be added as the experiment progresses and dry weights are measured. Early data is too small for conclusions; ANOVA needs at least two plants per treatment.

## Contributing

Issues and pull requests are welcome: more statistical tests (post-hoc Tukey), repeated-measures support across dates, Arabic-language plot labels, and input validation.

## License

MIT
