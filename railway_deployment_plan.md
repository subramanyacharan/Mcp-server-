# Railway Deployment Plan: Google MCP Server

Deploying your Google Docs & Gmail MCP Server to Railway is straightforward. A `railway.json` file has been added to automatically configure the build and start commands for Railway.

Here is the step-by-step plan to get your server running on Railway.

## 1. Prerequisites

Before deploying, ensure you have:
1. **Pushed your code to a GitHub repository.** Ensure that `railway.json` is included in the push.
2. **Run the local authentication once.** You must run `python auth.py` on your local machine to generate the `token.json` file.
3. Both `credentials.json` and `token.json` should be present on your local machine (but **NOT** committed to GitHub).

## 2. Prepare Environment Variables

You need to pass your Google authentication files as environment variables in Railway. Our code has been updated to automatically detect Railway (using `RAILWAY_ENVIRONMENT`), so it will auto-approve requests and use these tokens.

Gather the contents of the following files:
*   `credentials.json` (Your Google OAuth client secrets)
*   `token.json` (Your authorized user token)

You will need to create the following variables in Railway:
*   `GOOGLE_CREDENTIALS_JSON`: Copy and paste the entire JSON string from your `credentials.json`.
*   `GOOGLE_TOKEN_JSON`: Copy and paste the entire JSON string from your `token.json`.

> [!TIP]
> Minify the JSON (remove line breaks) before pasting it into the Railway dashboard if you encounter formatting issues.

## 3. Deployment Steps on Railway

1. **Login to Railway**: Go to [railway.app](https://railway.app/) and log in.
2. **Create a New Project**: Click **"New Project"** -> **"Deploy from GitHub repo"**.
3. **Select Repository**: Choose the repository containing your MCP server.
4. **Add Environment Variables**:
    *   Click on your newly created service in the Railway dashboard.
    *   Go to the **"Variables"** tab.
    *   Click **"New Variable"** and add `GOOGLE_CREDENTIALS_JSON` and `GOOGLE_TOKEN_JSON` as described in Step 2.
5. **Generate a Domain**:
    *   In the **"Settings"** tab, scroll down to **"Networking"**.
    *   Click **"Generate Domain"** to get a public URL for your API.
6. **Deploy**:
    *   Railway will automatically redeploy with the correct start command (from `railway.json`) and your new variables. You can monitor the build logs in the **"Deployments"** tab.

## 4. Testing the Deployment

Once the deployment is green, copy your generated Railway URL (e.g., `https://google-mcp-production.up.railway.app`) and test it via `curl` or Postman:

```bash
# Test Health Endpoint
curl https://YOUR_RAILWAY_URL/

# Test Tools Listing
curl https://YOUR_RAILWAY_URL/tools
```

> [!WARNING]
> Keep an eye on your Google API usage quotas. Since it's running in Railway, any valid incoming request to `/append_to_doc` or `/create_email_draft` will be executed immediately without human intervention due to auto-approval.
