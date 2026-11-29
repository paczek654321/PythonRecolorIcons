# About

This script recolors SVG-based icon themes to match the hue of a provided color.

# Dependencies

This script uses the [ColorAide](https://pypi.org/project/coloraide/) library for color manipulation.

# Usage

```bash
python3 main.py <color> <input path> <output path>
```

Alternatively, specify a custom cache directory:

```bash
python3 main.py <color> <input path> <output path> --cache_path_root=<cache path>
```

# Caching

By default, this script stores cached results in ~/.cache/PythonRecolorIcons to avoid recomputing the same transformations.

Caching cannot currently be disabled, and cached results are not cleaned up automatically.

Cache lookup is based on the input path and target color. Consequently, changes to source files will not be reflected in subsequent runs unless the corresponding cache is manually removed.