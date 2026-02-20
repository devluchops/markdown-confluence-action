"""Main entry point for Confluence Markdown Sync GitHub Action."""

import sys
from os.path import join

from dotenv import load_dotenv

from config import ConfigError, validate_and_load
from confluence import ConfluenceError, build_api_url, get_page, update_page_content
from converter import convert_markdown
from logger import setup_logger

# Load environment variables from .env file if present (for local testing)
load_dotenv()


def read_markdown_file(config: dict) -> str:
    """
    Read markdown file from workspace.

    Args:
        config: Configuration dictionary with 'workspace' and 'from' keys

    Returns:
        Markdown file content as string

    Raises:
        FileNotFoundError: If the file cannot be read
    """
    file_path = join(config['workspace'], config['from'])
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Markdown file not found: {config['from']}\n"
            f"Check the 'from' input in your workflow"
        )
    except IOError as e:
        raise IOError(f"Failed to read markdown file: {str(e)}")


def main() -> int:
    """
    Main orchestration function for syncing markdown to Confluence.

    Returns:
        Exit code: 0 for success, 1 for failure
    """
    logger = setup_logger()

    try:
        # Step 1: Validate configuration
        logger.info('Validating configuration...')
        config = validate_and_load()

        # Step 2: Read markdown file
        logger.info(f"Reading markdown from: {config['from']}")
        markdown_content = read_markdown_file(config)

        # Step 3: Convert markdown to HTML
        logger.info('Converting markdown to HTML')
        html_content = convert_markdown(markdown_content)

        # Step 4: Build API URL and auth
        url = build_api_url(config['cloud'], config['to'])
        auth = (config['user'], config['token'])

        # Determine base URL for logging
        if '://' in config['cloud']:
            base_display = config['cloud']
        else:
            base_display = f"https://{config['cloud']}.atlassian.net"
        logger.info(f"Connecting to Confluence: {base_display}")

        # Step 5: Fetch current page metadata
        logger.info(f"Fetching current page: {config['to']}")
        current_page = get_page(url, auth)

        # Step 6: Update page with new content
        current_version = current_page['version']['number']
        new_version = current_version + 1
        logger.info(f'Updating page (version {current_version} → {new_version})')
        updated_page = update_page_content(url, html_content, current_page, auth)

        # Step 7: Build and display success message
        page_link = updated_page['_links']['base'] + updated_page['_links']['webui']
        logger.info(f'✓ Successfully updated page: {page_link}')

        return 0

    except ConfigError as e:
        logger.error(f'Configuration error: {e}')
        return 1

    except FileNotFoundError as e:
        logger.error(f'File error: {e}')
        return 1

    except ConfluenceError as e:
        logger.error(f'Confluence API error: {e}')
        return 1

    except Exception as e:
        # Catch-all for unexpected errors
        logger.error(f'Unexpected error: {type(e).__name__}: {str(e)}')
        logger.error('Please report this issue at: https://github.com/optimum-vector-group/confluence-markdown-sync/issues')
        return 1


if __name__ == '__main__':
    sys.exit(main())
