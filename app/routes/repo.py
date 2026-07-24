import requests
import markdown2
from flask import Blueprint, render_template, request, abort, current_app
from flask_login import login_required, current_user
from ..models import Enrollment

repo_bp = Blueprint('repo', __name__)

GITHUB_HEADERS = {
    'User-Agent': 'EduPlatform',
    'Accept': 'application/vnd.github.v3+json',
}
TIMEOUT = 8


def _owner_repo(repo_url: str):
    """Extract 'owner/repo' from a GitHub URL."""
    parts = repo_url.rstrip('/').split('github.com/')
    return parts[1] if len(parts) > 1 else None


def gh_get(path: str) -> dict | list | None:
    url = f'https://api.github.com/{path}'
    try:
        r = requests.get(url, headers=GITHUB_HEADERS, timeout=TIMEOUT)
        if r.status_code == 200:
            return r.json()
    except requests.RequestException:
        pass
    return None


@repo_bp.route('/course/<int:enrollment_id>/repo')
@login_required
def repo_browser(enrollment_id):
    enrollment = Enrollment.query.filter_by(
        id=enrollment_id, student_id=current_user.id
    ).first_or_404()

    commission = enrollment.commission
    repo_url = commission.repo_url
    if not repo_url:
        abort(404)

    slug = _owner_repo(repo_url)
    if not slug:
        abort(404)

    browse_path = request.args.get('path', '')
    browse_path = browse_path.strip('/')

    # Repo metadata
    repo_meta = gh_get(f'repos/{slug}') or {}

    # Contents of current path
    contents_path = f'repos/{slug}/contents/{browse_path}' if browse_path else f'repos/{slug}/contents'
    contents = gh_get(contents_path) or []

    # If it's a single file (dict), redirect to raw view
    readme_html = None
    file_content = None
    file_name = None
    is_file = isinstance(contents, dict)

    if is_file:
        file_name = contents.get('name', '')
        download_url = contents.get('download_url')
        if download_url:
            try:
                raw = requests.get(download_url, timeout=TIMEOUT)
                raw_text = raw.text
                ext = file_name.rsplit('.', 1)[-1].lower() if '.' in file_name else ''
                if ext == 'md':
                    file_content = markdown2.markdown(raw_text, extras=['fenced-code-blocks', 'tables'])
                    is_file = 'md'
                else:
                    file_content = raw_text
                    is_file = ext or 'text'
            except Exception:
                file_content = '(No se pudo cargar el archivo)'
        contents = []
    else:
        # Sort: dirs first, then files
        contents = sorted(contents, key=lambda x: (0 if x['type'] == 'dir' else 1, x['name']))

        # Fetch README for directories
        readme_path = f'{browse_path}/README.md' if browse_path else 'README.md'
        readme_raw = gh_get(f'repos/{slug}/contents/{readme_path}')
        if readme_raw and isinstance(readme_raw, dict) and readme_raw.get('download_url'):
            try:
                r = requests.get(readme_raw['download_url'], timeout=TIMEOUT)
                readme_html = markdown2.markdown(r.text, extras=['fenced-code-blocks', 'tables'])
            except Exception:
                readme_html = None

    # Recent commits for current path
    commits_url = f'repos/{slug}/commits?per_page=10'
    if browse_path:
        commits_url += f'&path={browse_path}'
    commits = gh_get(commits_url) or []

    # Build breadcrumb from path
    breadcrumb = []
    if browse_path:
        parts = browse_path.split('/')
        for i, part in enumerate(parts):
            breadcrumb.append({
                'name': part,
                'path': '/'.join(parts[:i+1]),
            })

    return render_template(
        'courses/repo.html',
        enrollment=enrollment,
        commission=commission,
        course=commission.course,
        repo_meta=repo_meta,
        contents=contents,
        commits=commits,
        browse_path=browse_path,
        breadcrumb=breadcrumb,
        readme_html=readme_html,
        is_file=is_file,
        file_content=file_content,
        file_name=file_name,
        slug=slug,
    )
