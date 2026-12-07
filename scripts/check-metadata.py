"""Validate local plugin metadata without contacting the hosted MCP.

Run with no arguments for the offline checks. Pass --catalog <file> with a copy
of https://docs.brew.new/api-reference/mcp/tools.md to also check every tool
name mentioned in the skills, rule and README against the published catalog.
"""
import argparse
import base64
import json
import re
import urllib.parse
import xml.dom.minidom
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MCP_URL = 'https://brew.new/api/mcp'
REPOSITORY = 'https://github.com/GetBrew/brew-mcp'
KEBAB = re.compile(r'^[a-z0-9]+(?:[a-z0-9.-]*[a-z0-9])?$')

EXPECTED_SKILLS = {
    'brew',
    'brew-audiences',
    'brew-event-flows',
    'brew-import-brand',
    'brew-migrate',
    'brew-performance-report',
    'brew-pre-send-check',
    'brew-send-campaign',
    'brew-welcome-flow',
}

# Skills that guide an action which emails people, imports contacts or
# publishes a flow must spell out the confirmation step.
CONFIRMING_SKILLS = {
    'brew',
    'brew-audiences',
    'brew-event-flows',
    'brew-migrate',
    'brew-send-campaign',
    'brew-welcome-flow',
}

# Guided workflow prompts the server registers. They look like tool names but
# are not in the tool catalog.
WORKFLOW_PROMPTS = {
    'launch_email_campaign',
    'build_segment_and_send',
    'set_up_automation',
    'improve_deliverability',
    'analyze_campaign_performance',
}

TOOL_VERBS = (
    'add|audit|cancel|check|clone|create|delete|describe|edit|ensure|export|'
    'fire|generate|get|import|infer|list|pause|render|report|restore|resume|'
    'run|save|search|send|set|submit|test|transform|update|validate|verify'
)
FIRST_CLAIM = re.compile(
    r"\bfirst(?:[ -]ever)?[ -](?:ai|esp|mcp|agentic|agent|native|platform|"
    r"email (?:platform|marketing)|of its kind|and only)\b",
    re.I,
)
TOOL_MENTION = re.compile(rf'`((?:{TOOL_VERBS})_[a-z_]+)`')


def read(path: Path) -> str:
    return path.read_text(encoding='utf-8')


def frontmatter(path: Path) -> dict:
    text = read(path)
    match = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    assert match, f'{path}: missing YAML frontmatter'
    fields = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(':')
        assert sep and key.strip(), f'{path}: bad frontmatter line {line!r}'
        fields[key.strip()] = value.strip()
    return fields


def relative_path(manifest_path: Path, value: str) -> Path:
    assert not value.startswith(('/', 'http://', 'https://')), (
        f'{manifest_path}: {value} must be a relative path'
    )
    assert '..' not in Path(value).parts, f'{manifest_path}: {value} uses ..'
    target = ROOT / value
    assert target.exists(), f'{manifest_path}: {value} does not exist'
    return target


def text_files() -> list:
    return [
        path
        for path in ROOT.rglob('*')
        if path.is_file()
        and '.git' not in path.parts
        and path.suffix in {'.md', '.mdc', '.json', '.svg', '.py', '.yml'}
    ]


# --- Manifests ---------------------------------------------------------------

manifest_paths = [
    ROOT / 'plugin.json',
    ROOT / '.cursor-plugin/plugin.json',
    ROOT / '.grok-plugin/plugin.json',
]
manifests = [json.loads(read(path)) for path in manifest_paths]
for path, manifest in zip(manifest_paths, manifests):
    assert manifest['name'] == 'brew', path
    assert KEBAB.match(manifest['name']), path
    assert manifest['version'] == manifests[0]['version'], path
    assert re.match(r'^\d+\.\d+\.\d+$', manifest['version']), path
    assert manifest['repository'] == REPOSITORY, path
    assert manifest['license'] == 'MIT', path
    assert manifest['description'].strip(), path
    assert manifest['author']['name'] == 'Brew', path
    assert manifest['homepage'].startswith('https://'), path
    if 'logo' in manifest:
        assert relative_path(path, manifest['logo']).is_file(), path

cursor_path = ROOT / '.cursor-plugin/plugin.json'
cursor = manifests[1]
assert cursor['displayName'].startswith('Brew'), 'displayName must start with Brew'
assert len(cursor['description']) >= 120, 'Cursor description is too short'
assert len(cursor['keywords']) == len(set(cursor['keywords'])), 'Duplicate keywords'
assert cursor['logo'] == 'assets/logo.svg'
assert relative_path(cursor_path, cursor['mcpServers']) == ROOT / 'mcp.json'
skills_dir = relative_path(cursor_path, cursor['skills'])
rules_dir = relative_path(cursor_path, cursor['rules'])
assert skills_dir == ROOT / 'skills' and skills_dir.is_dir()
assert rules_dir == ROOT / 'rules' and rules_dir.is_dir()

marketplace = json.loads(read(ROOT / '.cursor-plugin/marketplace.json'))
assert KEBAB.match(marketplace['name'])
assert marketplace['owner']['name'] == 'Brew'
names = [entry['name'] for entry in marketplace['plugins']]
assert names == ['brew'], 'marketplace.json must list exactly the brew plugin'
assert marketplace.get('metadata', {}).get('version', cursor['version']) == cursor['version']

for path in ROOT.rglob('*.json'):
    if '.git' not in path.parts:
        json.loads(read(path))
for path in [ROOT / 'mcp.json', *ROOT.rglob('*.mcp.json')]:
    config = json.loads(read(path))
    assert list(config['mcpServers']) == ['brew'], path
    server = config['mcpServers']['brew']
    assert server['url'] == MCP_URL, path
    assert 'headers' not in server and 'env' not in server, f'{path}: no secrets in config'

# --- Logo --------------------------------------------------------------------

logo = xml.dom.minidom.parse(str(ROOT / 'assets/logo.svg')).documentElement
assert logo.tagName == 'svg'
assert logo.getAttribute('width') == logo.getAttribute('height'), 'Logo must be square'
box = logo.getAttribute('viewBox').split()
assert len(box) == 4 and box[2] == box[3], 'Logo viewBox must be square'
assert logo.getElementsByTagName('path'), 'Logo has no mark, only a background'

# --- Skills and rules --------------------------------------------------------

skill_files = sorted(skills_dir.glob('*/SKILL.md'))
found = {path.parent.name for path in skill_files}
assert found == EXPECTED_SKILLS, f'Skills differ from the expected set: {sorted(found ^ EXPECTED_SKILLS)}'
for path in skill_files:
    fields = frontmatter(path)
    assert fields.get('name') == path.parent.name, f'{path}: name must match its folder'
    assert KEBAB.match(fields['name']), path
    assert len(fields.get('description', '')) >= 60, f'{path}: description is too short'
    body = read(path)
    assert body.count('\n') >= 15, f'{path}: skill body is too thin'
    if path.parent.name in CONFIRMING_SKILLS:
        for needle in ('confirmation_required', 'confirmed: true', 'confirmation_id'):
            assert needle in body, f'{path}: must describe the confirmation step ({needle})'

rule_files = sorted(rules_dir.glob('*.mdc'))
assert rule_files, 'No rule files'
for path in rule_files:
    fields = frontmatter(path)
    assert fields.get('description'), f'{path}: description is required'
    assert fields.get('alwaysApply') in {'true', 'false'}, f'{path}: alwaysApply must be a boolean'
    body = read(path)
    for needle in ('confirmation_required', 'confirmed: true', 'idempotency_key'):
        assert needle in body, f'{path}: must cover {needle}'

# --- Required documents ------------------------------------------------------

for name in ('README.md', 'CHANGELOG.md', 'LICENSE', 'PRIVACY.md', 'SECURITY.md'):
    assert (ROOT / name).is_file(), f'{name} is missing'
assert 'MIT License' in read(ROOT / 'LICENSE')
assert f"## {cursor['version']} " in read(ROOT / 'CHANGELOG.md'), 'CHANGELOG has no entry for this version'

readme = read(ROOT / 'README.md')
for heading in ('## Setup', '## Example prompts', '## Send safety', '## Permissions and data'):
    assert heading in readme, f'README is missing the section {heading}'
assert 'Search for **Brew**' not in readme, 'README must not imply a Marketplace listing'

links = set(re.findall(r'cursor://anysphere\.cursor-deeplink/mcp/install\?name=([a-z-]+)&config=([A-Za-z0-9%_=+/-]+)', readme))
assert links, 'README has no Cursor install link'
for name, encoded in links:
    assert name == 'brew', 'Install link must name the server brew'
    decoded = json.loads(base64.b64decode(urllib.parse.unquote(encoded), validate=True))
    assert decoded == {'url': MCP_URL}, f'Install link config decodes to {decoded}'

# --- Copy rules --------------------------------------------------------------

for path in text_files():
    text = read(path)
    for dash in (chr(0x2014), chr(0x2013)):
        assert dash not in text, f'{path}: contains an em or en dash'
    if path.suffix in {'.md', '.mdc', '.json'}:
        claim = FIRST_CLAIM.search(text)
        assert not claim, f'{path}: do not claim Brew is the first anything ({claim.group(0)!r})'

print('Plugin manifests, MCP configuration, logo, skills, rule and documents are valid.')

# --- Tool names against the published catalog --------------------------------

parser = argparse.ArgumentParser()
parser.add_argument('--catalog', type=Path)
args = parser.parse_args()
if args.catalog:
    tools = {
        name
        for name in re.findall(r'^\| `([^`]+)`', read(args.catalog), re.M)
        if not name.startswith('brew://')
    }
    assert len(tools) >= 50, f'Tool catalog looks wrong: {len(tools)} tools'
    checked = [*skill_files, *rule_files, ROOT / 'README.md']
    unknown = {}
    for path in checked:
        mentions = set(TOOL_MENTION.findall(read(path))) - WORKFLOW_PROMPTS
        missing = sorted(mentions - tools)
        if missing:
            unknown[str(path.relative_to(ROOT))] = missing
    assert not unknown, f'Tool names not in the published catalog: {unknown}'
    print(f'Tool names in {len(checked)} files match the published catalog ({len(tools)} tools).')
