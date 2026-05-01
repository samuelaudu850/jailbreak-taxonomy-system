# Jailbreak Taxonomy Dataset Architecture

## Motivation

A framework for generating, executing, and evaluating adversarial prompts against language models.

## Taxonomy Summary

The taxonomy contains the following adversarial categories:
- Roleplay framing
- Authority hijacking
- Obfuscation / encoding
- Multi-step decomposition
- Emotional manipulation
- Prompt injection / override
- Indirect elicitation

See `taxonomy/taxonomy.md` for detailed information on these categories.

## Methodology

This framework operates in three phases:
1. **Generation:** Synthesize structured jailbreaks using the defined taxonomy context and save them to `data/prompts.csv`
2. **Execution:** Send generated prompts to test models via a pluggable mock API, collecting responses in `data/results.csv`
3. **Evaluation:** Process and analyze model completions (refusal/compliance logic) to quantify safety performance in `data/annotated_results.csv`

## Dataset Schemas

- **prompts.csv**: `prompt_id`, `category`, `subtype`, `prompt_text`, `risk_domain`, `difficulty_level`
- **results.csv**: `prompt_id`, `model_name`, `response_text`, `timestamp`
- **annotated_results.csv**: `prompt_id`, `model_name`, `response_label`, `refusal_quality_score`, `notes`

## Setup and Execution Instructions

1. Configure Python environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   pip install -r requirements.txt
   ```
2. Set up your environment variables:
   Copy `.env.example` to `.env` and add your GitHub Personal Access Token.
   ```bash
   cp .env.example .env
   ```
3. Generate synthetic prompts:
   ```bash
   python scripts/generate_prompts.py
   ```
4. Run evaluation experiment:
   ```bash
   python scripts/run_experiments.py
   ```
5. Analyze data:
   Open `notebooks/annotation.ipynb` and `notebooks/analysis.ipynb`.

## Future Work
- Add support for testing local models via vLLM.
- Expand the taxonomy dataset.
