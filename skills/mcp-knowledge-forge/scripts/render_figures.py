"""Render validated EW 2.0.0 knowledge and optional local source evidence as PNG."""
import argparse
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from knowledge_package import validate_file

INK = '#172b42'
EDGE = '#1e4e78'
FILL = '#edf5fc'
PALETTE = ('#1e66aa', '#a54735', '#2d7657', '#7552a0',
           '#906216', '#24697a', '#934b78', '#46516a')


class Renderer:
    def __init__(self, font_path=None):
        from PIL import Image, ImageDraw, ImageFont

        self.image = Image
        self.draw = ImageDraw
        self.font_api = ImageFont
        self.font_path = font_path or next((str(path) for path in (
            Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'),
            Path('/System/Library/Fonts/PingFang.ttc'),
            Path('C:/Windows/Fonts/msjh.ttc'),
        ) if path.is_file()), None)
        self.font_index = 3 if self.font_path and 'NotoSansCJK-Regular.ttc' in self.font_path else 0

    @lru_cache(maxsize=64)
    def font(self, size):
        if self.font_path:
            return self.font_api.truetype(self.font_path, size=size, index=self.font_index)
        return self.font_api.load_default(size=size)

    def text(self, draw, text, box, *, max_size=18, min_size=9, centered=False, prefer_single_line=False):
        x, y, width, height = box
        if not text:
            return
        sizes = range(max_size, min_size - 1, -1)
        options = [(size, False) for size in sizes] if prefer_single_line else []
        options.extend((size, True) for size in sizes)
        for size, wrap in options:
            font = self.font(size)
            glyphs = {ch for ch in text if not ch.isspace()}
            missing = bytes(font.getmask('\U0010ffff'))
            if any(bytes(font.getmask(ch)) == missing for ch in glyphs):
                raise ValueError('local font lacks a required glyph; supply --font')
            lines = []
            for paragraph in text.split('\n'):
                if not wrap:
                    lines.append(paragraph)
                    continue
                line = ''
                tokens = re.findall(r'[\x21-\x7e]+|[^\n]', paragraph)
                for token in tokens:
                    if line and font.getlength(line + token) > width:
                        lines.append(line.rstrip())
                        line = ''
                        token = token.lstrip()
                    if font.getlength(token) <= width:
                        line += token
                    else:
                        for char in token:
                            if line and font.getlength(line + char) > width:
                                lines.append(line)
                                line = ''
                            line += char
                lines.append(line.rstrip())
            block = '\n'.join(lines)
            left, top, right, bottom = draw.multiline_textbbox((0, 0), block, font=font, spacing=3)
            if right - left <= width and bottom - top <= height:
                dx = (width - right + left) / 2 if centered else 0
                dy = (height - bottom + top) / 2 if centered else 0
                draw.multiline_text((x + dx - left, y + dy - top), block, font=font, fill=INK,
                                    spacing=3, align='center' if centered else 'left')
                return
        raise ValueError('text does not fit its box; enlarge the layout without changing the text')

    def diagram(self, drawing):
        canvas = drawing['canvas']
        padding = 24
        im = self.image.new('RGB', (math.ceil(canvas['width']) + padding * 2,
                                    math.ceil(canvas['height']) + padding * 2), 'white')
        draw = self.draw.Draw(im)
        nodes = {node['node_id']: node for node in drawing['nodes']}

        def rect(box):
            x, y = box['x'] + padding, box['y'] + padding
            return x, y, x + box['width'], y + box['height']

        def port(endpoint):
            box = nodes[endpoint['node_id']]['box']
            return (box['x'] + box['width'] * endpoint['x'] + padding,
                    box['y'] + box['height'] * endpoint['y'] + padding)

        edge_paths = []
        for group in drawing['groups']:
            draw.rounded_rectangle(rect(group['box']), radius=8, fill='#f5f8fc', outline='#8ba4be', width=2)
        for edge in drawing['edges']:
            path = [port(edge['source']), *((point['x'] + padding, point['y'] + padding)
                     for point in edge['waypoints']), port(edge['target'])]
            edge_paths.append((edge, path))
            for start, end in zip(path, path[1:]):
                if edge['style'] == 'dashed':
                    dash(draw, start, end)
                else:
                    draw.line((start, end), fill=EDGE, width=2)

        for node in drawing['nodes']:
            x, y, right, bottom = rect(node['box'])
            box = x, y, right, bottom
            w, h = right - x, bottom - y
            shape = node['shape']
            if shape == 'rectangle':
                draw.rectangle(box, fill=FILL, outline=EDGE, width=2)
            elif shape == 'rounded_rectangle':
                draw.rounded_rectangle(box, radius=8, fill=FILL, outline=EDGE, width=2)
            elif shape in ('ellipse', 'terminal'):
                draw.ellipse(box, fill=EDGE if shape == 'terminal' and not node['label'] else FILL,
                             outline=EDGE, width=2)
            elif shape == 'diamond':
                draw.polygon(((x+w/2, y), (right, y+h/2), (x+w/2, bottom), (x, y+h/2)),
                             fill=FILL, outline=EDGE, width=2)
            label_width = w * (0.55 if shape == 'diamond' else 0.89)
            label_height = h * (0.43 if shape in ('diamond', 'ellipse') else 0.82)
            self.text(draw, node['label'], (x+(w-label_width)/2, y+(h-label_height)/2,
                                            label_width, label_height), centered=True, prefer_single_line=True)

        for edge, path in edge_paths:
            if edge['arrow'] in ('end', 'both'):
                arrow(draw, path[-2], path[-1])
            if edge['arrow'] in ('start', 'both'):
                arrow(draw, path[1], path[0])
            if edge['label']:
                a, b = max(zip(path, path[1:]), key=lambda pair: math.dist(*pair))
                x = min(max(4, (a[0]+b[0])/2-70), im.width - 144)
                y = min(max(4, (a[1]+b[1])/2-31), im.height - 40)
                self.text(draw, edge['label'], (x, y, 140, 30), max_size=14, centered=True)

        for group in drawing['groups']:
            x, y, right, bottom = rect(group['box'])
            self.text(draw, group['label'], (x+9, y+7, right-x-18, min(38, bottom-y-12)), max_size=16)
        return im

    def chart(self, chart):
        x_axis, y_axis = chart['x_axis'], chart['y_axis']
        categories = x_axis['categories']
        series = chart['series']
        w = max(850, min(4096, 170 + len(categories) * 61))
        h = 510
        im = self.image.new('RGB', (w, h), 'white')
        draw = self.draw.Draw(im)
        left, top, right, bottom = 120, 56, w-43, 345
        y_min, y_max = y_axis['minimum'], y_axis['maximum']
        x_min, x_max = x_axis['minimum'], x_axis['maximum']
        slots = {name: index for index, name in enumerate(categories)}
        step = (right-left) / max(1, len(categories))

        def y_pixel(y):
            return bottom - (y-y_min) / (y_max-y_min) * (bottom-top)

        def x_pixel(x):
            if categories:
                return left + (slots[x]+0.5)*step
            return left + (x-x_min)/(x_max-x_min)*(right-left)

        self.text(draw, axis_label(y_axis), (12, 8, w-24, 43))
        self.text(draw, axis_label(x_axis), (12, 410, w-24, 31), centered=True)
        y_ticks = y_axis['ticks'] or [y_min + (y_max-y_min)*i/5 for i in range(6)]
        for tick in y_ticks:
            y = y_pixel(tick)
            draw.line((left, y, right, y), fill='#d9e3ed')
            self.text(draw, format(tick, '.6g'), (1, y-9, left-4, 19), centered=True)
        if y_min <= 0 <= y_max:
            draw.line((left, y_pixel(0), right, y_pixel(0)), fill=INK, width=2)
        draw.line(((left, top), (left, bottom), (right, bottom)), fill=INK, width=2)
        if categories:
            for label in categories:
                self.text(draw, label, (x_pixel(label)-step/2, bottom+6, step, 56),
                          max_size=14, centered=True)
        else:
            x_ticks = x_axis['ticks'] or [x_min+(x_max-x_min)*i/5 for i in range(6)]
            for tick in x_ticks:
                self.text(draw, format(tick, '.6g'), (x_pixel(tick)-38, bottom+7, 76, 34),
                          max_size=13, centered=True)
        col_width = (w-26)/max(1, min(4, len(series)))
        for i, item in enumerate(series):
            color = PALETTE[i]
            coords = [(x_pixel(pt['x']), y_pixel(pt['y'])) for pt in item['points']]
            if chart['mark'] == 'bar':
                bar_width = step * 0.78 / len(series)
                for x, y in coords:
                    x += (i-len(series)/2) * bar_width
                    zero = y_pixel(0)
                    draw.rectangle((x, min(y, zero), x+bar_width, max(y, zero)), fill=color)
            else:
                if chart['mark'] == 'line' and len(coords) > 1:
                    draw.line(coords, fill=color, width=3)
                for x, y in coords:
                    draw.ellipse((x-3, y-3, x+3, y+3), fill=color)
            x, y = 16+(i%4)*col_width, 456+(i//4)*25
            draw.rectangle((x, y, x+13, y+13), fill=color)
            self.text(draw, item['name'], (x+19, y-2, col_width-24, 24), max_size=14)
        return im

    def preview(self, figure):
        if figure['drawing']:
            picture = self.diagram(figure['drawing'])
        elif figure['chart']:
            picture = self.chart(figure['chart'])
        else:
            picture = self.image.new('RGB', (650, 180), '#eef3f9')
            self.text(self.draw.Draw(picture), figure['description'], (26, 23, 598, 134),
                      max_size=19, min_size=9, centered=True)
        note_parts = list(figure['warnings'])
        if figure['chart'] and figure['chart']['data_quality'] == 'visually_estimated':
            note_parts.insert(0, 'visually_estimated')
        notes = '\n'.join(note_parts)
        width = max(picture.width, 650)
        footer = 28 + int(len(notes)/max(1, width//10)+len(note_parts))*24 if notes else 10
        if footer > 1800:
            raise ValueError('preview warnings exceed page capacity; put complete warnings in review evidence')
        result = self.image.new('RGB', (width, picture.height+60+footer), 'white')
        draw = self.draw.Draw(result)
        self.text(draw, f"{figure['title']}  [{figure['status']}]", (16, 9, width-32, 44), max_size=21)
        result.paste(picture, ((width-picture.width)//2, 60))
        self.text(draw, notes, (16, 67+picture.height, width-32, footer-8), max_size=17)
        return result

    def source(self, path, figure):
        region = figure['source_region']
        ref = figure['source_refs'][0]['locator']
        if path.suffix.lower() == '.pdf':
            import fitz

            if ref['kind'] != 'page' or not re.fullmatch(r'[1-9][0-9]*', ref['value'] or ''):
                raise ValueError('PDF evidence requires a physical page number in the first source_ref')
            with fitz.open(path) as doc:
                page_number = int(ref['value'])
                if page_number > len(doc):
                    raise ValueError('source page exceeds PDF page count')
                page = doc[page_number-1]
                clip = page.rect
                if region:
                    clip = fitz.Rect(*crop_bounds(clip.width, clip.height, region))
                scale = min(3, 1700/max(clip.width, clip.height))
                pixmap = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False)
                return self.image.frombytes('RGB', (pixmap.width, pixmap.height), pixmap.samples)
        with self.image.open(path) as original:
            if original.format not in ('PNG', 'JPEG', 'WEBP', 'TIFF'):
                raise ValueError('use a local PDF, PNG, JPEG, WEBP or TIFF as source evidence')
            if original.width * original.height > 25_000_000:
                raise ValueError('source image exceeds 25 megapixels')
            if getattr(original, 'n_frames', 1) != 1:
                raise ValueError('source evidence requires a single-frame image or a PDF')
            from PIL import ImageOps

            im = ImageOps.exif_transpose(original).convert('RGB')
        if region:
            im = im.crop(tuple(round(n) for n in crop_bounds(im.width, im.height, region)))
        im.thumbnail((1700, 1700))
        return im

    def pair(self, original, preview):
        original.thumbnail((max(900, preview.width), 1700))
        gap = 24
        w = original.width + preview.width + gap*3
        h = max(original.height, preview.height) + 75
        image = self.image.new('RGB', (w, h), '#e6eef6')
        draw = self.draw.Draw(image)
        self.text(draw, 'SOURCE', (gap, 12, original.width, 30))
        self.text(draw, 'REDRAW / REVIEW EVIDENCE', (2*gap+original.width, 12, preview.width, 30))
        image.paste(original, (gap, 50))
        image.paste(preview, (gap*2+original.width, 50))
        return image


def crop_bounds(width, height, region):
    x, y = region['x']*width, region['y']*height
    return x, y, x+region['width']*width, y+region['height']*height


def axis_label(axis):
    return f"{axis['label']} ({axis['unit']})" if axis['unit'] else axis['label']


def dash(draw, start, end):
    length = math.dist(start, end)
    for distance in range(0, math.ceil(length), 12):
        a, b = distance/length, min(distance+7, length)/length
        p, q = [(start[0]+t*(end[0]-start[0]), start[1]+t*(end[1]-start[1])) for t in (a,b)]
        draw.line((p, q), fill=EDGE, width=2)


def arrow(draw, start, tip):
    angle = math.atan2(tip[1]-start[1], tip[0]-start[0])
    length = min(11, math.dist(start, tip))
    wings = [(tip[0]-length*math.cos(angle+d), tip[1]-length*math.sin(angle+d))
             for d in (-0.48, 0.48)]
    draw.polygon((tip, *wings), fill=EDGE)


def render(knowledge_path, output_dir, *, source=None, source_crops=None, font=None):
    data, validation = validate_file(knowledge_path, visual_only=True)
    if not validation['valid']:
        raise ValueError(json.dumps(validation, ensure_ascii=False))
    if source:
        registered = data['sources'][0]
        if source.name != registered['filename']:
            raise ValueError('source basename differs from sources.filename')
        if registered['sha256']:
            with source.open('rb') as handle:
                if hashlib.file_digest(handle, 'sha256').hexdigest() != registered['sha256']:
                    raise ValueError('source does not match registered SHA-256')
    if not data['figures']:
        return {'visual_validation': 'NOT_APPLICABLE', 'figures': []}
    renderer = Renderer(font)
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    if output_dir.exists():
        raise FileExistsError(f'preview path already exists: {output_dir}')
    results = []
    with TemporaryDirectory(dir=output_dir.parent) as tmp:
        staging = Path(tmp) / 'preview'
        staging.mkdir()
        for figure in data['figures']:
            fid = figure['figure_id']
            preview = renderer.preview(figure)
            preview.save(staging / f'{fid}.png', 'PNG')
            evidence = None
            if source:
                original = renderer.source(source, figure)
            elif source_crops and (source_crops / f'{fid}.png').is_file():
                crop = source_crops / f'{fid}.png'
                original = renderer.source(crop, {**figure, 'source_region': None})
            else:
                original = None
            if original is not None:
                evidence = f'{fid}-comparison.png'
                renderer.pair(original, preview).save(staging / evidence, 'PNG')
            results.append({'figure_id': fid, 'preview': f'{fid}.png', 'comparison': evidence,
                            'rendering': 'UNSUPPORTED_PLACEHOLDER' if figure['type'] == 'unsupported' else 'RENDERED'})
        staging.rename(output_dir)
    return {'visual_validation': 'UNVERIFIED', 'figures': results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--output-dir', type=Path, required=True)
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument('--source', type=Path)
    source_group.add_argument('--source-crops', type=Path)
    parser.add_argument('--font')
    args = parser.parse_args()
    try:
        print(json.dumps(render(args.input, args.output_dir, source=args.source,
                                source_crops=args.source_crops, font=args.font),
                         ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, ImportError, RuntimeError, SyntaxError) as error:
        print(json.dumps({'visual_validation': 'UNVERIFIED', 'error': str(error)}, ensure_ascii=False),
              file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
