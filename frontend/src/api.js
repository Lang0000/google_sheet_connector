// src/api.js

/**
 * Retrieves the auth token from localStorage.
 */
const getToken = () => localStorage.getItem('authToken');

/**
 * A wrapper for the native fetch API to automatically handle auth tokens.
 * It will add the 'Authorization' header to every request except for auth routes.
 */
export const authFetch = async (url, options = {}) => {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers,
    };

    if (token && !url.startsWith('/api/auth')) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(url, { ...options, headers });

    if (response.status === 401 && !url.startsWith('/api/auth')) {
        localStorage.removeItem('authToken');
        window.location.reload();
        throw new Error('Session expired. Please log in again.');
    }

    return response;
};

/**
 * Saves the auth token to localStorage.
 */
export const saveToken = (token) => {
    localStorage.setItem('authToken', token);
};

/**
 * Removes the auth token from localStorage to log the user out.
 */
export const clearToken = () => {
    localStorage.removeItem('authToken');
};