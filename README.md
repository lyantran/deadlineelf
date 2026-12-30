# Deadline Elf

Deadline Elf is a personal agent that lives on a Fly.io Sprite and turns a builder deadline into a calm, shippable plan.

## What it does

- Counts down to the official Hack mas submission deadline.
- Splits work into four concrete shipping steps.
- Separates safe agent work from human approval stops: public posts, real money, wallet signing, and API key creation.
- Makes a live read only Fly Machines API call through a Sprites connector. The Fly token stays outside the Sprite.

## Demo

https://elf--deadlineelf--default--tr-n-quan.sprites.app/

The demo URL must be made public before final submission.

## Run

```bash
python3 app.py
python3 -m pytest tests -q
```

Open `/` for the dashboard, `/health` for health, or `/api/plan?task=Ship%20the%20demo&hours=48` for JSON.

## Connector

Fly Machines custom API connector through the Sprites gateway. No Fly token is stored in this repository or inside the Sprite process.
