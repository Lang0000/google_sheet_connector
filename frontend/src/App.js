import React, { useState, useRef, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { FiRefreshCw, FiUpload, FiClipboard, FiLogOut } from 'react-icons/fi';
import './App.css';
import DownloadModal from './components/DownloadModal';
import Navigation from './components/Navigation';
import EditSettingsModal from './components/EditSettingsModal';
import AvailableSheetsPage from './pages/AvailableSheetsPage';
import InstalledSheetsPage from './pages/InstalledSheetsPage';
import AuthPage from './pages/AuthPage';
import { authFetch, clearToken } from './api';

function App() {
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [isVerifying, setIsVerifying] = useState(true);
    const [serviceAccountEmail, setServiceAccountEmail] = useState('');
    const [copyTooltip, setCopyTooltip] = useState('Copy email');

    const [modalState, setModalState] = useState({ isOpen: false, sheet: null, defaultWorksheetId: null });
    const [editModalState, setEditModalState] = useState({ isOpen: false, item: null });
    const fileInputRef = useRef(null);
    const [refreshKey, setRefreshKey] = useState(0);
    const triggerRefresh = () => setRefreshKey(prev => prev + 1);

    useEffect(() => {
        const verifySession = async () => {
            const token = localStorage.getItem('authToken');
            if (!token) {
                setIsVerifying(false);
                return;
            }
            try {
                const verifyResponse = await authFetch('/api/auth/verify');
                if (verifyResponse.ok) {
                    setIsAuthenticated(true);
                    const emailResponse = await authFetch('/api/credentials/email');
                    if (emailResponse.ok) {
                        const emailData = await emailResponse.json();
                        setServiceAccountEmail(emailData.email || '');
                    }
                } else {
                    clearToken();
                }
            } catch (error) {
                clearToken();
            } finally {
                setIsVerifying(false);
            }
        };
        verifySession();
    }, []);

    const handleLoginSuccess = () => {
        setIsAuthenticated(true);
        const fetchEmail = async () => {
            try {
                const emailResponse = await authFetch('/api/credentials/email');
                if (emailResponse.ok) {
                    const emailData = await emailResponse.json();
                    setServiceAccountEmail(emailData.email || '');
                }
            } catch (error) {
            }
        };
        fetchEmail();
    };

    const handleLogout = () => {
        clearToken();
        setIsAuthenticated(false);
        setServiceAccountEmail('');
    };

    const handleCopyEmail = () => {
        if (serviceAccountEmail) {
            navigator.clipboard.writeText(serviceAccountEmail).then(() => {
                setCopyTooltip('Copied!');
                setTimeout(() => setCopyTooltip('Copy email'), 2000);
            }).catch(() => {
                setCopyTooltip('Error');
                setTimeout(() => setCopyTooltip('Copy email'), 2000);
            });
        }
    };

    const handleInstall = async (google_sheet_id, worksheet_id, column_types) => {
        try {
            const payload = { google_sheet_id, worksheet_id, column_types };
            const response = await authFetch('/api/databases', {
                method: 'POST',
                body: JSON.stringify(payload),
            });
            if (response.status !== 202) {
                const errorData = await response.json();
                throw new Error(errorData.detail || `An error occurred: ${response.statusText}`);
            }
            alert('Download/update task has been started. The list will refresh shortly.');
            setTimeout(triggerRefresh, 5000);
        } catch (err) {
            alert(`Error: ${err.message}`);
        }
    };

    const handleSaveSettings = async (sheetId, settings) => {
        try {
            const response = await authFetch(`/api/databases/${sheetId}`, {
                method: 'PATCH',
                body: JSON.stringify(settings),
            });
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Failed to save settings');
            }
            alert('Settings saved.');
            triggerRefresh();
        } catch (err) {
            alert(`Error: ${err.message}`);
        }
    };

    const handleCredentialUpload = async (event) => {
        const file = event.target.files[0];
        if (!file) return;
        const formData = new FormData();
        formData.append('file', file);
        try {
            const response = await fetch('/api/credentials/upload', {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${localStorage.getItem('authToken')}` },
                body: formData,
            });
            const result = await response.json();
            if (!response.ok) throw new Error(result.detail || 'File upload error');
            alert('Key successfully uploaded! The page will be reloaded.');
            window.location.reload();
        } catch (err) {
            alert(`Key upload error: ${err.message}`);
        }
    };

    const handleOpenModal = (sheet, defaultWorksheetId = null) => setModalState({ isOpen: true, sheet, defaultWorksheetId });
    const handleCloseModal = () => setModalState({ isOpen: false, sheet: null, defaultWorksheetId: null });
    const handleOpenEditModal = (item) => setEditModalState({ isOpen: true, item });
    const handleCloseEditModal = () => setEditModalState({ isOpen: false, item: null });

    if (isVerifying) {
        return <div className="loader">Verifying session...</div>;
    }

    if (!isAuthenticated) {
        return <AuthPage onLoginSuccess={handleLoginSuccess} />;
    }

    return (
        <Router>
            <div className="app-container">
                <header>
                    <div className="header-title-group">
                        <img src="/logo.png" alt="App Logo" className="app-logo" />
                        <h1>Google Sheets Connector</h1>
                    </div>
                    <div className="header-actions">
                        <button onClick={triggerRefresh} className="icon-button" title="Refresh data">
                            <FiRefreshCw />
                        </button>

                        <label htmlFor="file-upload" className="icon-button" title="Upload key">
                            <FiUpload />
                        </label>
                        <input
                            id="file-upload" type="file" accept=".json"
                            style={{ display: 'none' }} ref={fileInputRef}
                            onChange={handleCredentialUpload}
                        />

                        {serviceAccountEmail && (
                            <button onClick={handleCopyEmail} className="icon-button" title={copyTooltip}>
                                <FiClipboard />
                            </button>
                        )}

                        <button onClick={handleLogout} className="icon-button logout-btn" title="Log out">
                            <FiLogOut />
                        </button>
                    </div>
                </header>
                <main>
                    <Navigation />
                    <Routes>
                        <Route path="/" element={
                            <AvailableSheetsPage
                                key={`available-${refreshKey}`}
                                onOpenModal={handleOpenModal}
                                onNeedsRefresh={triggerRefresh}
                            />}
                        />
                        <Route path="/installed" element={
                            <InstalledSheetsPage
                                key={`installed-${refreshKey}`}
                                onNeedsRefresh={triggerRefresh}
                                onOpenEditModal={handleOpenEditModal}
                                onInstall={handleInstall}
                            />}
                        />
                    </Routes>
                </main>
                {modalState.isOpen && (
                    <DownloadModal
                        sheet={modalState.sheet}
                        onClose={handleCloseModal}
                        onInstall={handleInstall}
                        defaultWorksheetId={modalState.defaultWorksheetId}
                    />
                )}
                {editModalState.isOpen && (
                    <EditSettingsModal
                        item={editModalState.item}
                        onClose={handleCloseEditModal}
                        onSave={handleSaveSettings}
                    />
                )}
            </div>
        </Router>
    );
}

export default App;