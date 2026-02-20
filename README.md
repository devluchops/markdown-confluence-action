# Markdown to Confluence

[![GitHub marketplace](https://img.shields.io/badge/marketplace-markdown--to--confluence-blue?logo=github)](https://github.com/marketplace/actions/markdown-to-confluence)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Sync markdown files to Confluence Cloud pages from your GitHub Actions workflows.

## Features

- **GitHub Flavored Markdown**: Full support for tables, code blocks, strikethrough, task lists
- **Robust error handling**: Clear error messages with troubleshooting guidance
- **Dual URL support**: Works with both Atlassian Cloud subdomains and self-hosted instances
- **Version conflict handling**: Automatic handling of concurrent page edits
- **Type-safe**: Built with Python 3.12 and complete type hints
- **Production-ready**: Comprehensive input validation and API error handling

## Quick Start

### 1. Generate a Confluence API token

1. Go to [Atlassian API Tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Click **Create API token**
3. Give it a name (e.g., "GitHub Actions")
4. Copy the token

### 2. Add secrets to your repository

In your repository: Settings → Secrets and variables → Actions → New repository secret

- Name: `CONFLUENCE_TOKEN`
- Value: Your Confluence API token

### 3. Use in your workflow

```yaml
- name: Sync README to Confluence
  uses: DevLuchOps/markdown-to-confluence@v2
  with:
    from: './README.md'
    to: '123456'
    cloud: 'your-subdomain'
    user: 'your.email@example.com'
    token: ${{ secrets.CONFLUENCE_TOKEN }}
```

## Input Parameters

| Parameter | Required | Description |
|-----------|----------|-------------|
| `from` | Yes | Path to markdown file (relative to repository root) |
| `to` | Yes | Confluence page ID (numeric) |
| `cloud` | Yes | Confluence subdomain (e.g., `acme`) or full URL (e.g., `https://company.com`) |
| `user` | Yes | Email address of the API token owner |
| `token` | Yes | Confluence API token |

## Finding Your Page ID

The page ID is in the URL when you view a Confluence page:

**Atlassian Cloud:**
```
https://<subdomain>.atlassian.net/wiki/spaces/<space>/pages/<page-id>/<title>
                                                              ^^^^^^^^^
```

**Self-hosted:**
```
https://<your-domain>/wiki/spaces/<space>/pages/<page-id>/<title>
                                                 ^^^^^^^^^
```

Example: `https://acme.atlassian.net/wiki/spaces/DOC/pages/123456/MyPage`
→ Page ID is `123456`

## Usage Examples

### Sync README on Push

```yaml
name: Sync Documentation

on:
  push:
    branches: [main]
    paths:
      - 'README.md'

jobs:
  sync:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Sync README to Confluence
        uses: DevLuchOps/markdown-to-confluence@v2
        with:
          from: './README.md'
          to: '123456'
          cloud: 'acme'
          user: 'bot@example.com'
          token: ${{ secrets.CONFLUENCE_TOKEN }}
```

### Sync Multiple Files

```yaml
name: Sync All Documentation

on:
  push:
    branches: [main]

jobs:
  sync:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        include:
          - file: './README.md'
            page_id: '123456'
          - file: './docs/api.md'
            page_id: '789012'
          - file: './docs/setup.md'
            page_id: '345678'
    steps:
      - uses: actions/checkout@v4

      - name: Sync ${{ matrix.file }}
        uses: DevLuchOps/markdown-to-confluence@v2
        with:
          from: ${{ matrix.file }}
          to: ${{ matrix.page_id }}
          cloud: ${{ vars.CONFLUENCE_CLOUD }}
          user: ${{ vars.CONFLUENCE_USER }}
          token: ${{ secrets.CONFLUENCE_TOKEN }}
```

### Sync on Release

```yaml
name: Update Release Notes

on:
  release:
    types: [published]

jobs:
  sync:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Sync CHANGELOG to Confluence
        uses: DevLuchOps/markdown-to-confluence@v2
        with:
          from: './CHANGELOG.md'
          to: '456789'
          cloud: 'acme'
          user: ${{ secrets.CONFLUENCE_USER }}
          token: ${{ secrets.CONFLUENCE_TOKEN }}
```

### Self-Hosted Confluence

```yaml
- name: Sync to Self-Hosted Confluence
  uses: DevLuchOps/markdown-to-confluence@v2
  with:
    from: './README.md'
    to: '123456'
    cloud: 'https://confluence.mycompany.com'  # Full URL
    user: 'bot@mycompany.com'
    token: ${{ secrets.CONFLUENCE_TOKEN }}
```

## Supported Markdown Features

This action uses GitHub Flavored Markdown (GFM) extensions:

- ✅ **Tables** - Converted to Confluence tables
- ✅ **Fenced code blocks** - With syntax highlighting
- ✅ **Task lists** - `- [ ]` and `- [x]`
- ✅ **Strikethrough** - `~~text~~`
- ✅ **Autolinks** - URLs automatically linkified
- ✅ **Headings** - All levels supported
- ✅ **Lists** - Ordered and unordered
- ✅ **Blockquotes** - `>` quotes
- ✅ **Emphasis** - Bold, italic, code

### Known Limitations

- **Images are not uploaded** - Images must be hosted externally and referenced via URL

## Troubleshooting

### Authentication Failed (HTTP 401)

```
[ERROR] Authentication failed (HTTP 401)
[ERROR] Check your 'user' and 'token' inputs
```

**Solution:**
- Verify your email address is correct
- Regenerate your API token at: https://id.atlassian.com/manage-profile/security/api-tokens
- Ensure the token is saved as a GitHub secret

### Page Not Found (HTTP 404)

```
[ERROR] Page not found (HTTP 404)
[ERROR] Check the 'to' input - page ID must be valid
```

**Solution:**
- Verify the page ID from the Confluence URL
- Ensure the page hasn't been deleted
- Check that the user has access to view the page

### Markdown File Not Found

```
[ERROR] Markdown file not found: ./docs/README.md
```

**Solution:**
- Verify the file path is correct (relative to repository root)
- Ensure `actions/checkout@v4` runs before this action
- Check for typos in the `from` parameter

### Connection Failed

```
[ERROR] Connection failed: https://invalid.atlassian.net
[ERROR] Check the 'cloud' input format
```

**Solution:**
- For Atlassian Cloud: use subdomain only (e.g., `acme`, not `acme.atlassian.net`)
- For self-hosted: use full URL with protocol (e.g., `https://confluence.company.com`)
- Remove trailing slashes from URLs

### Version Conflict (HTTP 409)

```
[ERROR] Version conflict (HTTP 409)
[ERROR] The page was modified by another user
```

**Solution:**
- Re-run the workflow - it will sync with the latest version
- Avoid multiple workflows updating the same page simultaneously

### Successful Output

When everything works:

```
[INFO] Validating configuration...
[INFO] Reading markdown from: ./README.md
[INFO] Converting markdown to HTML
[INFO] Connecting to Confluence: https://acme.atlassian.net
[INFO] Fetching current page: 123456
[INFO] Updating page (version 5 → 6)
[INFO] ✓ Successfully updated page: https://acme.atlassian.net/wiki/spaces/DOC/pages/123456
```

## Development

**Requirements:**
- Python 3.12+
- Docker
- [act](https://github.com/nektos/act) for local testing

**Local testing:**

1. Clone the repository:
```bash
git clone https://github.com/DevLuchOps/markdown-to-confluence.git
cd markdown-to-confluence
```

2. Create `.secrets` file:
```bash
INPUT_FROM=./README.md
INPUT_TO=123456
INPUT_CLOUD=your-subdomain
INPUT_USER=your.email@example.com
INPUT_TOKEN=your-api-token
```

3. Run with act:
```bash
act -b --secret-file .secrets
```

## License

MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
