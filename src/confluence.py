"""Confluence Cloud REST API client with comprehensive error handling."""

from typing import Dict, Tuple

import requests


class ConfluenceError(Exception):
    """Raised when Confluence API operations fail."""
    pass


def build_api_url(cloud: str, page_id: str) -> str:
    """
    Build Confluence REST API URL for the given page.

    Supports both subdomain format (e.g., 'acme') and full URL format
    (e.g., 'https://company.com').

    Args:
        cloud: Confluence cloud subdomain or full base URL
        page_id: Confluence page ID

    Returns:
        Complete API URL for the page content endpoint
    """
    if '://' in cloud:
        # Full URL - remove trailing slash if present
        base_url = cloud.rstrip('/')
        return f"{base_url}/wiki/rest/api/content/{page_id}"
    else:
        # Subdomain format
        return f"https://{cloud}.atlassian.net/wiki/rest/api/content/{page_id}"


def get_page(url: str, auth: Tuple[str, str]) -> Dict:
    """
    Fetch current page metadata from Confluence.

    Args:
        url: API URL for the page
        auth: Tuple of (username, api_token) for authentication

    Returns:
        Page metadata including id, type, title, and version

    Raises:
        ConfluenceError: If the API request fails with detailed error message
    """
    try:
        response = requests.get(url, auth=auth, timeout=30)

        # Handle specific HTTP status codes
        if response.status_code == 401:
            raise ConfluenceError(
                'Authentication failed (HTTP 401)\n'
                "Check your 'user' and 'token' inputs\n"
                'Generate a token at: https://id.atlassian.com/manage-profile/security/api-tokens'
            )
        elif response.status_code == 403:
            raise ConfluenceError(
                'Access forbidden (HTTP 403)\n'
                'The user does not have permission to view this page\n'
                "Check your 'user' has access to the page"
            )
        elif response.status_code == 404:
            raise ConfluenceError(
                'Page not found (HTTP 404)\n'
                "Check the 'to' input - page ID must be valid\n"
                f'Attempted to fetch page: {url}'
            )
        elif response.status_code == 429:
            raise ConfluenceError(
                'Rate limited (HTTP 429)\n'
                'Too many requests to Confluence API\n'
                'Wait a few minutes and try again'
            )
        elif response.status_code >= 500:
            raise ConfluenceError(
                f'Confluence server error (HTTP {response.status_code})\n'
                'The Confluence service is experiencing issues\n'
                'Try again later or check Atlassian status page'
            )
        elif response.status_code != 200:
            raise ConfluenceError(
                f'Unexpected HTTP status {response.status_code}\n'
                f'Response: {response.text[:200]}'
            )

        # Parse and validate JSON response
        try:
            page_data = response.json()
        except ValueError as e:
            raise ConfluenceError(
                f'Invalid JSON response from Confluence: {str(e)}\n'
                f'Response text: {response.text[:200]}'
            )

        # Validate required fields are present
        required_fields = ['id', 'type', 'title', 'version']
        missing_fields = [f for f in required_fields if f not in page_data]
        if missing_fields:
            raise ConfluenceError(
                f'Invalid page data - missing fields: {", ".join(missing_fields)}\n'
                f'Response: {page_data}'
            )

        if 'number' not in page_data.get('version', {}):
            raise ConfluenceError(
                'Invalid page data - missing version number\n'
                f'Response: {page_data}'
            )

        return page_data

    except requests.exceptions.ConnectionError as e:
        raise ConfluenceError(
            f'Connection failed: {url}\n'
            "Check the 'cloud' input format\n"
            f'Error: {str(e)}'
        )
    except requests.exceptions.Timeout:
        raise ConfluenceError(
            f'Request timeout connecting to: {url}\n'
            'The Confluence server took too long to respond'
        )
    except requests.exceptions.RequestException as e:
        raise ConfluenceError(
            f'Network error: {str(e)}\n'
            f'Failed to connect to: {url}'
        )


def update_page_content(
    url: str,
    html: str,
    current_page: Dict,
    auth: Tuple[str, str]
) -> Dict:
    """
    Update Confluence page with new HTML content.

    Args:
        url: API URL for the page
        html: HTML content to upload
        current_page: Current page metadata (from get_page)
        auth: Tuple of (username, api_token) for authentication

    Returns:
        Updated page metadata including _links for web UI

    Raises:
        ConfluenceError: If the update fails with detailed error message
    """
    # Construct update payload
    content = {
        'id': current_page['id'],
        'type': current_page['type'],
        'title': current_page['title'],
        'version': {'number': current_page['version']['number'] + 1},
        'body': {
            'editor': {
                'value': html,
                'representation': 'editor'
            }
        }
    }

    try:
        response = requests.put(url, json=content, auth=auth, timeout=30)

        # Handle specific HTTP status codes
        if response.status_code == 401:
            raise ConfluenceError(
                'Authentication failed during update (HTTP 401)\n'
                "Check your 'user' and 'token' inputs"
            )
        elif response.status_code == 403:
            raise ConfluenceError(
                'Access forbidden during update (HTTP 403)\n'
                'The user does not have permission to edit this page'
            )
        elif response.status_code == 404:
            raise ConfluenceError(
                'Page not found during update (HTTP 404)\n'
                'The page may have been deleted'
            )
        elif response.status_code == 409:
            raise ConfluenceError(
                'Version conflict (HTTP 409)\n'
                'The page was modified by another user\n'
                'Try running the action again to sync with the latest version'
            )
        elif response.status_code == 429:
            raise ConfluenceError(
                'Rate limited during update (HTTP 429)\n'
                'Too many requests to Confluence API\n'
                'Wait a few minutes and try again'
            )
        elif response.status_code >= 500:
            raise ConfluenceError(
                f'Confluence server error during update (HTTP {response.status_code})\n'
                'The Confluence service is experiencing issues'
            )
        elif response.status_code != 200:
            raise ConfluenceError(
                f'Update failed with HTTP {response.status_code}\n'
                f'Response: {response.text[:200]}'
            )

        # Parse and validate JSON response
        try:
            updated_page = response.json()
        except ValueError as e:
            raise ConfluenceError(
                f'Invalid JSON response after update: {str(e)}\n'
                f'Response text: {response.text[:200]}'
            )

        # Validate response structure
        if '_links' not in updated_page:
            raise ConfluenceError(
                'Invalid update response - missing _links\n'
                f'Response: {updated_page}'
            )

        required_links = ['base', 'webui']
        missing_links = [l for l in required_links if l not in updated_page['_links']]
        if missing_links:
            raise ConfluenceError(
                f'Invalid update response - missing links: {", ".join(missing_links)}\n'
                f'Response: {updated_page}'
            )

        return updated_page

    except requests.exceptions.ConnectionError as e:
        raise ConfluenceError(
            f'Connection failed during update: {url}\n'
            f'Error: {str(e)}'
        )
    except requests.exceptions.Timeout:
        raise ConfluenceError(
            f'Request timeout during update: {url}\n'
            'The Confluence server took too long to respond'
        )
    except requests.exceptions.RequestException as e:
        raise ConfluenceError(
            f'Network error during update: {str(e)}'
        )
