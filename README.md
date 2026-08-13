# Forge & Field Small Engine Repair

A lightweight, responsive single-page website for a fictional small-engine repair business. This is a portfolio demonstration by Dimension Eight Labs; it does not represent a real business and does not transmit form data.

## Local preview

From the repository root:

```sh
python3 -m http.server 8000
```

Then open `http://127.0.0.1:8000/` in a browser.

## Validation

```sh
python3 scripts/validate_static_site.py
```

The site has no runtime or build dependencies. AWS Amplify can publish the four deployable files directly using `amplify.yml`.
