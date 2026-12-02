"""Semantic validation for EW Knowledge Schema 2.0.0 figures."""
import re


ACTIVE_OR_SECRET = re.compile(
    r'(?:\b(?:https?|ftp|file|javascript|data):\s*(?://|image/|text/|application/|alert\()'
    r'|\bjavascript\s*:|\bdata\s*:[^\n]{0,80};base64,|(?<!\w)//[\w-]+(?:\.[\w-]+)+[/?:]'
    r'|<\s*/?\s*(?:svg|html|script|iframe|object|embed|link|style|img|body|a|div|span|canvas|video|audio|form|input|meta)\b'
    r'|\b(?:onload|onerror)\s*=|-----BEGIN [A-Z ]*PRIVATE KEY-----'
    r'|\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})\b'
    r'|\bBearer\s+[\w.+/=\-]{12,}'
    r'|\b(?:api[_ -]?key|access[_ -]?token|password|passwd|secret|token)\s*[:=]\s*["\']?[\w.+/=\-]{8,}'
    r'|(?:密碼|權杖|金鑰)\s*[:：=]\s*["\']?[\w.+/=\-]{8,}'
    r'|\b(?:eval|exec|alert)\s*\(["\x27]|\b(?:document\.(?:write|createElement)|subprocess\.(?:run|Popen)|os\.system)\s*\('
    r'|(?m:^\s*#!\s*/|^\s*```\s*(?:bash|sh|zsh|python|javascript|html|svg)\b))',
    re.IGNORECASE,
)


def _strings(value, path='$'):
    pending = [(value, path)]
    while pending:
        item, loc = pending.pop()
        if isinstance(item, dict):
            pending.extend((val, f'{loc}.{key}') for key, val in item.items())
        elif isinstance(item, list):
            pending.extend((val, f'{loc}[{i}]') for i, val in enumerate(item))
        elif isinstance(item, str):
            yield item, loc


def _contained(box, container):
    return (box['x'] >= container.get('x', 0) and box['y'] >= container.get('y', 0)
            and box['x'] + box['width'] <= container.get('x', 0) + container['width'] + 1e-9
            and box['y'] + box['height'] <= container.get('y', 0) + container['height'] + 1e-9)


def _unique(objects, key, fid, errors):
    result = {}
    for obj in objects:
        value = obj[key]
        if value in result:
            errors.append(f'{fid}: duplicate {key} {value}')
        result[value] = obj
    return result


def _drawing(drawing, fid, errors):
    nodes = _unique(drawing['nodes'], 'node_id', fid, errors)
    _unique(drawing['edges'], 'edge_id', fid, errors)
    _unique(drawing['groups'], 'group_id', fid, errors)
    canvas = drawing['canvas']
    for nid, node in nodes.items():
        if not _contained(node['box'], canvas):
            errors.append(f'{fid}/{nid}: node outside canvas')
    for group in drawing['groups']:
        if not _contained(group['box'], canvas):
            errors.append(f"{fid}/{group['group_id']}: group outside canvas")
        for nid in group['node_ids']:
            if nid not in nodes or not _contained(nodes[nid]['box'], group['box']):
                errors.append(f"{fid}/{group['group_id']}: invalid group member {nid}")
    for edge in drawing['edges']:
        points = []
        for end in ('source', 'target'):
            endpoint = edge[end]
            node = nodes.get(endpoint['node_id'])
            if node is None:
                errors.append(f"{fid}/{edge['edge_id']}: unknown {end} node")
                continue
            box = node['box']
            points.append((box['x'] + box['width'] * endpoint['x'],
                           box['y'] + box['height'] * endpoint['y']))
        path = [(pt['x'], pt['y']) for pt in edge['waypoints']]
        if any(x > canvas['width'] or y > canvas['height'] for x, y in path):
            errors.append(f"{fid}/{edge['edge_id']}: waypoint outside canvas")
        if len(points) == 2:
            path = [points[0], *path, points[1]]
            if any(a == b for a, b in zip(path, path[1:])):
                errors.append(f"{fid}/{edge['edge_id']}: zero-length segment")


def _chart(chart, fid, errors):
    x_axis, y_axis = chart['x_axis'], chart['y_axis']
    categories = x_axis['categories']
    numeric_range = (x_axis['minimum'], x_axis['maximum'])
    if categories:
        if numeric_range != (None, None):
            errors.append(f'{fid}: categorical x-axis requires null numeric bounds')
    elif None in numeric_range or numeric_range[0] >= numeric_range[1]:
        errors.append(f'{fid}: numeric x-axis requires ascending bounds')
    if y_axis['minimum'] >= y_axis['maximum']:
        errors.append(f'{fid}: y-axis requires ascending bounds')
    if chart['mark'] == 'bar' and not (categories and y_axis['minimum'] <= 0 <= y_axis['maximum']):
        errors.append(f'{fid}: bars require categorical x-axis and visible zero baseline')
    for axis_key, axis in (('x_axis', x_axis), ('y_axis', y_axis)):
        ticks = axis['ticks']
        if ticks and (axis['minimum'] is None or axis['maximum'] is None
                      or ticks != sorted(ticks)
                      or not axis['minimum'] <= ticks[0] <= ticks[-1] <= axis['maximum']):
            errors.append(f'{fid}: {axis_key} ticks must ascend within numeric bounds')
    _unique(chart['series'], 'name', fid, errors)
    for series in chart['series']:
        seen = set()
        for point in series['points']:
            x, y = point['x'], point['y']
            x_ok = x in categories if categories else (
                type(x) in (int, float) and None not in numeric_range
                and numeric_range[0] <= x <= numeric_range[1])
            if not x_ok or not y_axis['minimum'] <= y <= y_axis['maximum']:
                errors.append(f'{fid}: point outside declared axis bounds or category')
            if chart['mark'] == 'bar' and x in seen:
                errors.append(f'{fid}: duplicate bar category in series')
            seen.add(x)


def validate_figures(data, sources, records, errors, warnings):
    # Every source is a filename, never a path or a resource reference.
    for src in sources.values():
        filename = src['filename']
        if (filename in ('', '.', '..') or re.search(r'[\\/:\x00-\x1f\x7f]', filename)
                or not filename.strip() or len(filename.encode('utf-8', errors='replace')) > 240):
            errors.append(f"{src['source_id']}: source filename must be a bounded basename")
    figures = _unique(data['figures'], 'figure_id', '$.figures', errors)
    linked = set()
    for kid, rec in records.items():
        for fid in rec['figure_refs']:
            if fid not in figures:
                errors.append(f'{kid}: missing figure {fid}')
            else:
                linked.add(fid)
    counts = dict.fromkeys(('complete', 'partial', 'unsupported'), 0)
    complexity = 0
    for fid, figure in figures.items():
        status = figure['status']
        counts[status] += 1
        if fid not in linked:
            errors.append(f'{fid}: figure has no related record')
        for ref in figure['source_refs']:
            if ref['source_id'] not in sources:
                errors.append(f"{fid}: missing source {ref['source_id']}")
            locator = ref['locator']
            if locator['kind'] == 'unlocated':
                if locator['value'] is not None or status == 'complete':
                    errors.append(f'{fid}: unlocated figure must use null and cannot be complete')
            elif locator['value'] is None:
                errors.append(f'{fid}: missing source location')
            elif locator['kind'] == 'page' and not re.fullmatch(r'[1-9][0-9]*', locator['value']):
                errors.append(f'{fid}: figure page locator must be a positive physical page number')
        region = figure['source_region']
        if region and not _contained(region, {'width': 1, 'height': 1}):
            errors.append(f'{fid}: source region outside page or image')
        if status in ('partial', 'unsupported') and not figure['warnings']:
            errors.append(f'{fid}: concrete warning required')
        if figure['drawing']:
            drawing = figure['drawing']
            _drawing(drawing, fid, errors)
            complexity += len(drawing['nodes']) + len(drawing['edges']) + len(drawing['groups'])
            complexity += sum(len(edge['waypoints']) for edge in drawing['edges'])
        if figure['chart']:
            chart = figure['chart']
            _chart(chart, fid, errors)
            complexity += sum(len(series['points']) for series in chart['series'])
            if chart['data_quality'] == 'visually_estimated' and status != 'partial':
                errors.append(f'{fid}: visually estimated chart needs partial status and warning')
        warnings.extend(f'{fid}: {warning}' for warning in figure['warnings'])
    if complexity > 12000:
        errors.append('2.0.0 knowledge exceeds 12000 drawing elements and data points')
    for value, path in _strings(data):
        if ACTIVE_OR_SECRET.search(value) or re.search(r'[\ud800-\udfff\x00-\x08\x0b\x0c\x0e-\x1f]', value):
            errors.append(f'{path}: active content, credential pattern or invalid text')
    return {'figure_count': len(figures), 'figure_status_counts': counts,
            'visual_validation': 'UNVERIFIED'}
