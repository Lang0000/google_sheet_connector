import React, { useState, useEffect } from 'react';
import { saveToken } from '../api';
import './AuthPage.css';

const AuthPage = ({ onLoginSuccess }) => {
    const [isSetup, setIsSetup] = useState(false);
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const checkStatus = async () => {
            try {
                const response = await fetch('/api/auth/status');
                if (!response.ok) throw new Error('Failed to check server status.');
                const data = await response.json();
                setIsSetup(data.is_setup);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };
        checkStatus();
    }, []);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        if (isSetup) {
            try {
                const formData = new URLSearchParams();
                formData.append('username', 'admin');
                formData.append('password', password);

                const response = await fetch('/api/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                    body: formData,
                });

                const data = await response.json();
                if (!response.ok) throw new Error(data.detail || 'Incorrect password.');

                saveToken(data.access_token);
                onLoginSuccess();
            } catch (err) {
                setError(err.message);
                setLoading(false);
            }
        } else {
            if (password !== confirmPassword) {
                setError('Passwords do not match.');
                setLoading(false);
                return;
            }
            try {
                const response = await fetch('/api/auth/setup', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ password }),
                });
                const data = await response.json();
                if (!response.ok) throw new Error(data.detail || 'Failed to set password.');

                saveToken(data.access_token);
                onLoginSuccess();
            } catch (err) {
                setError(err.message);
                setLoading(false);
            }
        }
    };

    if (loading && !error) {
        return <div className="loader">Checking server status...</div>;
    }

    return (
        <div className="auth-container">
            <form className="auth-form" onSubmit={handleSubmit}>
                <img src="/logo.png" alt="App Logo" className="auth-logo" />
                <h2>{isSetup ? 'Administrator Login' : 'Create Administrator Password'}</h2>
                <p className="auth-subtitle">
                    {isSetup ? 'Enter your password to continue.' : 'This is the first launch. Please set a password to secure the application.'}
                </p>

                {error && <div className="error-message">{error}</div>}

                <div className="form-group">
                    <label htmlFor="password">Password</label>
                    <input type="password" id="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
                </div>

                {!isSetup && (
                    <div className="form-group">
                        <label htmlFor="confirm-password">Confirm Password</label>
                        <input type="password" id="confirm-password" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} required />
                    </div>
                )}

                <button type="submit" className="auth-button" disabled={loading}>
                    {loading ? 'Loading...' : (isSetup ? 'Log In' : 'Create and Log In')}
                </button>
            </form>
        </div>
    );
};

export default AuthPage;