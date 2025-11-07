import httpx
import os

from tableau_client import TableauClient


def main():
    """Example usage of Tableau REST API client"""

    # Get credentials from environment variables
    server_url = os.getenv("TABLEAU_SERVER_URL", "https://tableau.example.com")
    token_name = os.getenv("TABLEAU_TOKEN_NAME", "")
    token_value = os.getenv("TABLEAU_TOKEN_VALUE", "")
    site_id = os.getenv("TABLEAU_SITE_ID", "")  # Empty string for default site
    workbook_id = os.getenv("TABLEAU_WORKBOOK_ID", "")

    if not token_name or not token_value:
        print("Error: TABLEAU_TOKEN_NAME and TABLEAU_TOKEN_VALUE must be set")
        print("\nExample usage:")
        print("export TABLEAU_SERVER_URL='https://tableau.example.com'")
        print("export TABLEAU_TOKEN_NAME='your-token-name'")
        print("export TABLEAU_TOKEN_VALUE='your-token-secret'")
        print("export TABLEAU_SITE_ID='your-site-id'  # optional, defaults to default site")
        print("export TABLEAU_WORKBOOK_ID='workbook-id-to-refresh'")
        return

    try:
        # Create client and sign in
        client = TableauClient(server_url, site_id)
        client.sign_in(token_name, token_value)

        # Refresh workbook if ID provided
        if workbook_id:
            job = client.refresh_workbook(workbook_id)
            print(f"Job ID: {job.get('id')}")
            print(f"Job Type: {job.get('type')}")
            print(f"Job Status: {job.get('finishCode', 'In Progress')}")
        else:
            print("No workbook ID provided, skipping refresh")
            print("Set TABLEAU_WORKBOOK_ID environment variable to refresh a workbook")

        # Sign out
        client.sign_out()

    except httpx.HTTPStatusError as e:
        print(f"HTTP Error: {e.response.status_code}")
        print(f"Response: {e.response.text}")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
