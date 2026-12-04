# MAD2 Revision Notes

Selected concepts for classroom teaching and exam revision.

## 1. SQL Injection (SQLi)

SQL injection is a security vulnerability in which untrusted input is interpreted as part of an SQL statement instead of ordinary data. It occurs when an application fails to keep database instructions separate from user-provided values.

### Login example

A user enters a username and password into a login form. The backend receives the values, looks up the user and verifies the password against the stored password hash.

| Scenario | Backend handling | Result |
|---|---|---|
| Normal login | Treats input as data | Valid credentials are accepted |
| SQL injection risk | Input may be interpreted as database instructions | Authentication and data integrity may be compromised |
| Protected login | Parameter binding keeps input separate from instructions | Unexpected input remains ordinary data |

```mermaid
flowchart TD
  A["Login form"] --> B["Backend"]
  B --> C["Parameterized user lookup"]
  C --> D["Verify password hash"]
  D --> E{"Valid credentials?"}
  E -->|Yes| F["Grant access"]
  E -->|No| G["Reject login"]
```

### Why does this happen?

The vulnerability is in backend query construction, not in the login box itself. Mixing untrusted data with SQL instructions creates ambiguity about how the database should interpret the input.

### Possible consequences

- Authentication bypass
- Unauthorized access to confidential data
- Modification or deletion of database records, depending on permissions

### Prevention

- Use parameterized queries or prepared statements.
- Use ORM methods safely and avoid constructing raw SQL from input.
- Validate input as an additional measure, not a substitute for parameterization.
- Restrict database permissions.
- Store passwords using secure password hashing, not plaintext.

```python
# SQLite-style parameter binding
cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
# Verify the supplied password against the stored password hash.
```

Parameters are treated as data, not SQL syntax.

## 2. Vue Router and the `#` Symbol

Consider the URL:

```text
http://localhost:8080/#/player/rohit/t20
```

| URL part | Meaning |
|---|---|
| `http://localhost:8080/` | Main address where the Vue application runs |
| `#` | Beginning of the URL fragment |
| `/player/rohit/t20` | Route handled by Vue Router in Hash Mode |

In hash-based routing, changing the fragment does not cause the browser to request a new document from the server. Vue Router can handle navigation on the frontend and render the matched component through `<router-view>`.

### Hash Mode vs History Mode

| Hash Mode | History Mode |
|---|---|
| `localhost:8080/#/player` | `localhost:8080/player` |
| Contains `#` | Does not require `#` |
| Usually no special server fallback required | Direct visits or refreshes generally need server fallback configuration |
| Default browser routing mode in Vue Router 3 | Explicitly configured in Vue Router 3 |

In Vue Router 4, the router history implementation is explicitly selected (e.g. `createWebHashHistory()` or `createWebHistory()`).

**Exam rule:** The `#` is not part of the route path matched by a hash-mode router. Not every Vue Router application uses `#`.

## 3. localStorage, Promises and Vue Lifecycle Hooks

### Scenario

A Vue application checks for a saved authentication token when mounted, validates it asynchronously and updates the UI according to the result.

Illustrative version of the implementation discussed:

```javascript
mounted() {
    const storedToken = localStorage.getItem('userToken');

    if (storedToken) {
        this.validateToken(storedToken)
            .then(user => {
                this.user = user;
                this.isAuthenticated = true;
            })
            .catch(err => {
                localStorage.removeItem('userToken');
                this.isAuthenticated = false;
            });
    }
}
```

### Visualization

```text
mounted()
    ↓
Check localStorage for token
    ↓ (token exists)
validateToken(storedToken) → Promise pending
    ├── Fulfilled → .then() → set user, isAuthenticated = true
    └── Rejected  → .catch() → remove token, isAuthenticated = false
```

### Explanation of all five options

1. **Refreshing the page clears localStorage — Incorrect.** LocalStorage generally persists across refreshes and browser sessions. It can be cleared explicitly or by browser policies.
2. **If token validation fails, the token is removed — Correct.** The `.catch()` handler removes the saved token, preventing automatic login using that token on future page loads, assuming removal succeeds.
3. **`isAuthenticated` may remain false even though a token exists — Correct.** Assuming the flag starts false, it remains false while validation is pending. Token presence does not guarantee validity.
4. **sessionStorage should always be used instead of localStorage — Incorrect.** Persistence depends on application requirements. Both are accessible to JavaScript, so storing sensitive tokens there can carry XSS risks. Secure HttpOnly cookies may be appropriate depending on the design.
5. **Changing routes while validation is pending does not automatically cancel the Promise — Correct for the discussed implementation.** The callback may still run and assign data on the original component instance. If that component was unmounted, those assignments do not necessarily update the currently visible UI. Explicit cancellation or stale-result checks can be used when appropriate.

| Stage | Token exists | `isAuthenticated` (initially false) |
|---|---|---|
| Before validation | Yes | false |
| Pending | Yes | false |
| Successful validation | Yes | true |
| Failed validation | No | false |

| Concept | Behaviour |
|---|---|
| localStorage | Generally persists across refreshes and browser sessions |
| sessionStorage | Survives refreshes; normally ends when the tab's session ends |
| `mounted()` | Runs when the component is mounted |
| `.then()` | Handles a fulfilled Promise |
| `.catch()` | Handles rejection or errors in the preceding chain |
| Route change | Does not automatically cancel a Promise |

**Correct options: 2, 3 and 5.**

## 4. Permalink

**Permalink = Permanent + Link**

A permalink is a stable, unique URL that identifies a specific resource, such as an article, blog post, discussion or product, and is not expected to change over time.

### Example

Suppose you visit a blog website.

- `https://example.com/` — Homepage URL.
- `https://example.com/posts/123` — Permalink to a specific article.

Even if new articles are added to the website, the permalink is intended to continue pointing to the same article.

## 5. REST APIs, JavaScript Hydration and JAMStack

| Concept / issue | Matching description |
|---|---|
| A. Chatty nature of REST APIs | 2. May require multiple API calls to fetch data for a single view |
| B. Limitation of REST as a query mechanism | 4. Does not allow clients to specify exactly what data is required in one request by default |
| C. JavaScript Hydration | 1. Static HTML is enhanced with event handlers after initial page load |
| D. JAMStack approach | 3. Focuses on decoupling storage, logic and presentation using APIs |

### A → 2: Chatty nature of REST APIs

Chatty means the client may need to communicate with the server many times. For example, a profile page might need separate requests for user information, posts and comments. Although the user sees only one page, multiple API calls may be needed to build it.

### B → 4: Limitation of REST as a query mechanism

REST endpoints generally return a server-defined resource representation. For example, a user endpoint might return name, email, address and phone even when the client only needs the name. REST can support field selection through custom query parameters, but it does not provide a standard flexible field-selection mechanism by default. GraphQL, in contrast, allows clients to describe the fields they want in a query.

**Difference:** Chatty nature is about the number of requests; the query limitation is about control over the returned data.

### C → 1: JavaScript Hydration

When a page is pre-rendered or server-rendered, the browser initially receives HTML. It can display the content before the JavaScript application becomes interactive. Hydration connects the client-side application and its event handlers to that existing HTML. For example, a displayed button becomes functional once the click handler is attached.

### D → 3: JAMStack approach

JAM originally stands for JavaScript, APIs and Markup. The presentation is separated from backend services and data storage. Markup can be pre-rendered, JavaScript handles interactions, and APIs provide dynamic functionality and data. This decoupling allows the frontend and backend to be developed and deployed separately.

**Correct matching: A–2, B–4, C–1, D–3.**
