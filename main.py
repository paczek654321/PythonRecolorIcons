from pathlib import Path
from coloraide import Color
import xml.etree.ElementTree as ET
import re, argparse, os, sys, hashlib


COLOR_PATTERN = re.compile(
	r"""
	\#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})\b
	|
	\b(?:rgb|rgba|hsl|hsla|hwb|lab|lch|oklab|oklch|color)\s*\([^)]*\)
	""",
	re.IGNORECASE | re.VERBOSE
)

def is_svg(path):
	try:
		root = ET.parse(path).getroot()
		return root.tag == "{http://www.w3.org/2000/svg}svg"
	except (ET.ParseError, OSError, ValueError):
		return False

def get_file_paths(path):
	for file_path in Path(path).rglob('*'):
		if file_path.is_file():
			yield file_path

def transform_color(string):
	try:
		color = Color(string).convert("hsv")
		color.set("hue", args.hue)
		return color.convert("srgb").to_string(hex=True)
	except Exception:
		return string

def generate_output_path(file_path):
	path = cache_path / file_path.relative_to(args.input_path)
	path.parent.mkdir(parents=True, exist_ok=True)
	
	return path

def process_svg_file(path):
	content = path.read_text(encoding="utf-8")

	content = COLOR_PATTERN.sub(lambda match: transform_color(match.group()), content)

	generate_output_path(path).write_text(content, encoding="utf-8")

def generate_cache_path():
	input_path_hash = hashlib.sha256(str(args.input_path).encode()).hexdigest()

	return Path(f"{args.cache_path_root}/{args.input_path.name} ({args.hex}) - {input_path_hash}")

def parse_args():
	parser = argparse.ArgumentParser(
		prog='Recolor Icons',
		description='This scripts can recolor and SVG icon theme to match a hue'
	)

	parser.add_argument('color', type=Color)
	parser.add_argument('input_path', type=Path)
	parser.add_argument('output_path', type=Path)

	parser.add_argument('--cache_path_root', type=Path,
		default=Path(os.environ.get('XDG_CACHE_HOME', os.path.expanduser('~/.cache')) + "/PythonRecolorIcons"),
		help=f"Defaults to $XDG_CACHE_HOME/PythonRecolorIcons or ~/.cache/PythonRecolorIcons")

	args = parser.parse_args()

	if (not args.input_path.exists()):
		print(f"The input path ({args.input_path}) does not exist!")
		sys.exit(1)

	args.color = args.color.convert("hsv")
	args.hue = args.color.get("hue")
	args.hex = args.color.convert("srgb").to_string(hex=True)

	return args

args = parse_args()

cache_path = generate_cache_path()

if (args.output_path.exists()):
	print(f"Error: Output path already exists ({args.output_path})")
	sys.exit(1)

if (not cache_path.exists()):
	for path in get_file_paths(args.input_path):
		if (is_svg(path)):
			process_svg_file(path)
		else:
			Path(path).copy(generate_output_path(path))

args.output_path.parent.mkdir(parents=True, exist_ok=True)
cache_path.copy(args.output_path)