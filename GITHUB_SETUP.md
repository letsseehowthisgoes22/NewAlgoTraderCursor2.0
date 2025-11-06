# GitHub Setup Instructions

## Step 1: Create GitHub Personal Access Token

GitHub no longer accepts passwords. You need a Personal Access Token:

1. Go to: https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Name it: "Trading System"
4. Select scopes: **repo** (full control of private repositories)
5. Click "Generate token"
6. **COPY THE TOKEN** - you won't see it again!

## Step 2: Create GitHub Repository

1. Go to: https://github.com/new
2. Repository name: `NewAlgoTraderCursor2.0` (or your choice)
3. Choose Public or Private
4. **DO NOT** initialize with README (we already have files)
5. Click "Create repository"

## Step 3: Add Remote and Push

Run these commands (username: rwtredin):

```bash
# Add remote repository
git remote add origin https://github.com/rwtredin/NewAlgoTraderCursor2.0.git

# Push to GitHub (will prompt for username and token)
git push -u origin main
```

**Copy these commands:**
```bash
git remote add origin https://github.com/rwtredin/NewAlgoTraderCursor2.0.git
git push -u origin main
```

When prompted:
- **Username**: rwtredin@gmail.com (or your GitHub username)
- **Password**: Paste your Personal Access Token (not your actual password)

## Alternative: Use SSH (More Secure)

If you prefer SSH:

```bash
# Add SSH remote
git remote add origin git@github.com:rwtredin/NewAlgoTraderCursor2.0.git

# Push
git push -u origin main
```

## Troubleshooting

If you get authentication errors:
- Make sure you're using the Personal Access Token, not your password
- Check that the token has "repo" scope
- Try: `git remote set-url origin https://YOUR_TOKEN@github.com/rwtredin/NewAlgoTraderCursor2.0.git`

