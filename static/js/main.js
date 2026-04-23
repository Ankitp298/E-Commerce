const API_BASE = "/api";

// ---------------------------------------------------------------------------
// Token helpers
// ---------------------------------------------------------------------------

function getToken()            { return localStorage.getItem("access_token");  }
function getRefreshToken()     { return localStorage.getItem("refresh_token"); }

function setTokens(access, refresh) {
    localStorage.setItem("access_token",  access);
    if (refresh) localStorage.setItem("refresh_token", refresh);
}

function clearTokens() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
}

// ---------------------------------------------------------------------------
// Token refresh
// ---------------------------------------------------------------------------

let _refreshPromise = null; // prevents concurrent refresh races

function refreshAccessToken() {
    if (_refreshPromise) return _refreshPromise;

    _refreshPromise = new Promise(function (resolve, reject) {
        const refresh = getRefreshToken();
        if (!refresh) { reject("no_refresh_token"); return; }

        $.ajax({
            url: API_BASE + "/auth/token/refresh/",
            method: "POST",
            contentType: "application/json",
            data: JSON.stringify({ refresh }),
            success: function (res) {
                // SimpleJWT rotates the refresh token on each use — save both
                setTokens(res.access, res.refresh || null);
                resolve(res.access);
            },
            error: function () {
                clearTokens();
                reject("refresh_failed");
            },
        });
    }).finally(function () {
        _refreshPromise = null;
    });

    return _refreshPromise;
}

// ---------------------------------------------------------------------------
// Core API helpers
// ---------------------------------------------------------------------------

function buildHeaders(withAuth) {
    const headers = { "Content-Type": "application/json" };
    const token   = getToken();
    if (withAuth && token) headers["Authorization"] = "Bearer " + token;
    return headers;
}

/**
 * Makes an authenticated AJAX call.
 * On 401, refreshes the token once and retries automatically.
 *
 * @param {string}   method          - HTTP verb
 * @param {string}   url             - path relative to API_BASE
 * @param {*}        data            - request body (GET → ignored)
 * @param {Function} successCallback
 * @param {Function} [errorCallback] - receives the jqXHR error object
 * @param {boolean}  [_isRetry]      - internal flag; do not pass manually
 */
function apiRequest(method, url, data, successCallback, errorCallback, _isRetry) {
    const fullUrl = API_BASE + url;
    const options = {
        url:     fullUrl,
        method:  method,
        headers: buildHeaders(true),
        success: successCallback,
        error: function (err) {
            if (err.status === 401 && !_isRetry) {
                // Try to refresh, then replay the original request once
                refreshAccessToken()
                    .then(function () {
                        apiRequest(method, url, data, successCallback, errorCallback, true);
                    })
                    .catch(function () {
                        // Refresh failed — user must log in again
                        window.location.href = "/login/";
                    });
            } else {
                if (typeof errorCallback === "function") errorCallback(err);
            }
        },
    };

    if (method !== "GET" && data !== undefined) {
        options.data = JSON.stringify(data);
    }

    $.ajax(options);
}

function apiGet(url, successCallback, errorCallback) {
    apiRequest("GET", url, undefined, successCallback, errorCallback);
}

function apiPost(url, data, successCallback, errorCallback) {
    apiRequest("POST", url, data, successCallback, errorCallback);
}

// ---------------------------------------------------------------------------
// Logout
// ---------------------------------------------------------------------------

function logoutUser() {
    const $btn    = $("#logout-btn");
    const refresh = getRefreshToken();

    // Disable button immediately to prevent double-clicks
    $btn.addClass("disabled").text("Logging out…");

    function finishLogout() {
        clearTokens();
        window.location.href = "/";
    }

    if (!refresh) {
        // No refresh token stored — just clear and redirect
        finishLogout();
        return;
    }

    // Tell the backend to blacklist the refresh token
    $.ajax({
        url:         API_BASE + "/auth/logout/",
        method:      "POST",
        contentType: "application/json",
        headers:     buildHeaders(true),
        data:        JSON.stringify({ refresh }),
        complete: function () {
            // Always clear locally, regardless of server response
            // (token is blacklisted on success; on error the user is still logged out locally)
            finishLogout();
        },
    });
}