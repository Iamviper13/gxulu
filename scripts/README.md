# Scripts

All build work lives here. No batch ships without a script.

## Naming
- `ship_<name>.py` - Python batches (config, content, docs)
- `ship-batch-web-NN-<name>.ps1` - PowerShell batches (frontend)

## Running
    python scripts\ship_<name>.py
    .\scripts\ship-batch-web-NN-<name>.ps1

## Next batches to write
- `ship_web_00_discipline.py` - writes the PowerShell template
  (ship-batch-web-template.ps1) and fleshes out verify_website.py
- `ship-batch-web-01b-scaffold.ps1` - writes Base.astro + index.astro
  and runs the first green build