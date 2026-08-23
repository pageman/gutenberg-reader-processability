---
name: arxiv-api-access
description: Respectful arXiv API access with rate limiting, error handling, and bulk data alternatives. Use for fetching arXiv papers, metadata queries, PDF downloads, large-scale data collection, or when encountering HTTP 429 rate limit errors.
---

# arXiv API Access

This skill provides battle-tested patterns for accessing arXiv data while respecting rate limits and avoiding bans.

## Core Rate Limit Rules

**Official Limits:**
- API queries: **1 request per 3 seconds** (20/min, 1,200/hour)
- PDF downloads: **1 per 3-5 seconds**
- Batch size: Max **1,000 records** per request
- Daily soft cap: ~10,000-20,000 downloads per IP

**Critical Enforcement Factors:**
- Cloud IPs (AWS, GCP, Azure) face stricter limits
- Peak hours (9 AM-5 PM EST weekdays) = tighter enforcement
- Sequential ID iteration (2001.00001, 2001.00002...) = scraper signature
- Missing/generic User-Agent = immediate suspicion

## Decision Tree: Which Approach?

```
Papers needed?
├─ <1,000        → Use API with rate limiting (hours)
├─ 1,000-10,000  → API + caching + patience (days-weeks)
├─ >10,000       → Use bulk data (S3 bucket, Kaggle)
└─ Real-time     → API + RSS feeds
```

## Pattern 1: Safe API Access (Small Scale)

For <1,000 papers. Use the provided script:

```bash
python /home/ubuntu/skills/arxiv-api-access/scripts/safe_fetch.py \
  --query "cat:quant-ph" \
  --max-results 100 \
  --output results.json
```

**Manual implementation:**
```python
import time
import requests

def fetch_arxiv(query, max_results=100):
    """Fetch with guaranteed 3-second intervals."""
    base_url = "http://export.arxiv.org/api/query"
    headers = {
        'User-Agent': 'ManusResearch/1.0 (https://manus.im; research@manus.im)'
    }
    
    params = {
        'search_query': query,
        'max_results': max_results,
        'sortBy': 'submittedDate',
        'sortOrder': 'descending'
    }
    
    time.sleep(3.0)  # MANDATORY: 3-second minimum
    response = requests.get(base_url, params=params, headers=headers, timeout=30)
    
    if response.status_code == 429:
        wait = int(response.headers.get('Retry-After', 60))
        print(f"Rate limited. Waiting {wait}s...")
        time.sleep(wait)
        return fetch_arxiv(query, max_results)  # Retry once
    
    return response
```

**Key elements:**
1. **3-second sleep** before every request (non-negotiable)
2. **Proper User-Agent** with contact info
3. **Handle 429 errors** with exponential backoff
4. **Timeout** to prevent hanging

## Pattern 2: Large-Scale Collection (>10,000 papers)

**NEVER use API for large-scale collection.** Use bulk data instead.

### Option A: AWS S3 Bucket (Recommended)

```bash
# One-time setup
pip install awscli
aws configure  # User provides credentials

# Download entire corpus or subset
aws s3 sync s3://arxiv/pdf/ ./arxiv_pdfs/ \
  --request-payer requester \
  --exclude "*" \
  --include "2024*"  # Filter by year
```

**Cost:** ~$0.09/GB data transfer (much cheaper than API time)

### Option B: Kaggle Dataset

```bash
# Install Kaggle CLI
pip install kaggle

# Download metadata (2M+ papers, ~3GB JSON)
kaggle datasets download -d Cornell-University/arxiv
unzip arxiv.zip
```

**Content:** Metadata only (titles, abstracts, authors, categories, dates)
**Updated:** Monthly
**Cost:** Free

### Option C: OpenAlex API (Alternative)

```python
# More generous rate limits: 100,000 requests/day
import requests

def fetch_from_openalex(arxiv_id):
    """Fetch arXiv paper via OpenAlex (includes citations)."""
    url = f"https://api.openalex.org/works/https://arxiv.org/abs/{arxiv_id}"
    headers = {'User-Agent': 'mailto:your@email.edu'}
    response = requests.get(url, headers=headers)
    return response.json()
```

**Advantages:** Citation graphs, more lenient rate limits, enriched metadata

## Pattern 3: Handling Rate Limit Errors

When you encounter HTTP 429:

```python
def fetch_with_circuit_breaker(url, max_failures=5):
    """Stop requests after repeated failures."""
    failure_count = 0
    
    while failure_count < max_failures:
        try:
            time.sleep(3.0)
            response = requests.get(url)
            
            if response.status_code == 429:
                wait = int(response.headers.get('Retry-After', 2 ** failure_count))
                print(f"Rate limited. Waiting {wait}s (failure {failure_count+1}/{max_failures})")
                time.sleep(wait)
                failure_count += 1
                continue
            
            return response  # Success
            
        except Exception as e:
            print(f"Error: {e}")
            failure_count += 1
            time.sleep(10)
    
    raise Exception(f"Failed after {max_failures} attempts. Switch to bulk data.")
```

**When circuit breaker triggers:** Stop API approach, switch to bulk data.

## Pattern 4: Efficient Metadata Queries

**Bad (makes N requests):**
```python
for arxiv_id in ['2024.12345', '2024.12346', ...]:
    fetch_arxiv(f'id:{arxiv_id}')  # 1 request per paper
```

**Good (makes 1 request per 100 papers):**
```python
def batch_fetch(arxiv_ids, batch_size=100):
    """Fetch multiple papers in single request."""
    results = []
    for i in range(0, len(arxiv_ids), batch_size):
        batch = arxiv_ids[i:i+batch_size]
        query = ' OR '.join([f'id:{aid}' for aid in batch])
        
        time.sleep(3.0)
        response = fetch_arxiv(query, max_results=batch_size)
        results.extend(parse_response(response))
    
    return results
```

**Speedup:** 100× fewer requests

## Pattern 5: Resumable Collection

For long-running collections that may be interrupted:

```python
import json
import os

class ProgressTracker:
    """Track completed items to enable resume."""
    def __init__(self, checkpoint_file='arxiv_progress.json'):
        self.checkpoint_file = checkpoint_file
        self.completed = self.load()
    
    def load(self):
        if os.path.exists(self.checkpoint_file):
            with open(self.checkpoint_file, 'r') as f:
                return set(json.load(f))
        return set()
    
    def save(self):
        with open(self.checkpoint_file, 'w') as f:
            json.dump(list(self.completed), f)
    
    def mark_done(self, arxiv_id):
        self.completed.add(arxiv_id)
        if len(self.completed) % 100 == 0:
            self.save()  # Checkpoint every 100 items
    
    def is_done(self, arxiv_id):
        return arxiv_id in self.completed

# Usage
tracker = ProgressTracker()
for arxiv_id in all_ids:
    if tracker.is_done(arxiv_id):
        continue  # Skip already fetched
    
    fetch_and_process(arxiv_id)
    tracker.mark_done(arxiv_id)
```

## Common Query Patterns

```python
# By category
query = "cat:cs.AI"  # AI papers
query = "cat:quant-ph"  # Quantum physics

# By date range
query = "submittedDate:[20240101 TO 20241231]"  # 2024 papers

# By author
query = "au:Hinton"

# By title keywords
query = "ti:quantum AND ti:computing"

# Combined
query = "cat:cs.LG AND submittedDate:[20250101 TO *]"  # Recent ML papers

# Multiple categories (OR)
query = "cat:cs.AI OR cat:cs.LG OR cat:cs.CL"
```

## Red Flags That Trigger Bans

**Avoid these patterns:**
1. ❌ Requests faster than 3 seconds
2. ❌ Sequential ID iteration (2024.00001, 2024.00002...)
3. ❌ Missing User-Agent or generic "Python-urllib"
4. ❌ Ignoring 429 errors and retrying immediately
5. ❌ Scraping during peak hours (9 AM-5 PM EST)
6. ❌ Using rotating proxies to bypass limits
7. ❌ Downloading same resource repeatedly

**Safe patterns:**
1. ✅ 3+ second intervals with random jitter (±0.5s)
2. ✅ Query-based fetching (not ID iteration)
3. ✅ Custom User-Agent with contact email
4. ✅ Exponential backoff on 429 errors
5. ✅ Off-peak hours (nights, weekends)
6. ✅ Single IP with proper identification
7. ✅ Caching to avoid redundant requests

## Emergency Recovery

**If IP is blocked:**
1. Stop all requests immediately
2. Wait 24 hours (typical ban duration)
3. Switch to bulk data approach
4. If urgent, email help@arxiv.org with:
   - Institutional affiliation
   - Research purpose
   - Apology for violation
   - Proposed respectful approach

**Prevention is better than recovery.** Rate limits exist to protect a non-profit service.

## Quick Reference Scripts

All scripts in `/home/ubuntu/skills/arxiv-api-access/scripts/`:

- `safe_fetch.py` - Rate-limited API fetching with progress tracking
- `bulk_download.py` - AWS S3 bulk data download helper
- `validate_dataset.py` - Check for missing/corrupted data

Run with `--help` for usage details.

## Additional Resources

- **API documentation:** https://arxiv.org/help/api/
- **Bulk data guide:** https://arxiv.org/help/bulk_data
- **Rate limit analysis:** `/home/ubuntu/skills/arxiv-api-access/references/rate_limit_deep_dive.md`
- **Legal considerations:** `/home/ubuntu/skills/arxiv-api-access/references/legal_ethical.md`

## Success Metrics

**You're doing it right if:**
- No HTTP 429 errors for >1 hour of operation
- Collection completes without IP blocks
- Response times remain <2 seconds
- Can resume after interruption

**Warning signs:**
- Frequent 429 errors (>1 per 100 requests)
- Increasing response times (>5 seconds)
- Timeout errors
- Sudden connection failures

If warning signs appear, slow down immediately or switch to bulk data.
