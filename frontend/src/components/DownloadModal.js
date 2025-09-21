import React, { useState, useEffect } from 'react';
import './DownloadModal.css';
import { authFetch } from '../api';

const sqliteTypes = ['TEXT', 'INTEGER', 'REAL', 'NUMERIC', 'DATE', 'BLOB'];

const DownloadModal = ({ sheet, onClose, onInstall, defaultWorksheetId }) => {
    const [details, setDetails] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [selectedWorksheetId, setSelectedWorksheetId] = useState('');
    const [columnTypes, setColumnTypes] = useState({});

    useEffect(() => {
        document.body.style.overflow = 'hidden';
        return () => {
            document.body.style.overflow = 'unset';
        };
    }, []);

    useEffect(() => {
        const fetchDetailsAndInit = async () => {
            if (!sheet || !sheet.id) return;

            try {
                setLoading(true);
                setError('');
                const response = await authFetch(`/api/databases/${sheet.id}`);
                if (!response.ok) {
                    throw new Error('Failed to load worksheet details.');
                }
                const data = await response.json();
                setDetails(data);

                if (data.worksheets && data.worksheets.length > 0) {
                    const initialWorksheetId = defaultWorksheetId || data.worksheets[0].id;
                    const initialWorksheet = data.worksheets.find(ws => ws.id === initialWorksheetId);

                    if (initialWorksheet) {
                        setSelectedWorksheetId(String(initialWorksheet.id));
                        const initialTypes = {};
                        initialWorksheet.columns.forEach(colName => {
                            const key = colName || `(empty_column_${Math.random()})`;
                            initialTypes[key] = 'TEXT';
                        });
                        setColumnTypes(initialTypes);
                    }
                }
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };

        fetchDetailsAndInit();
    }, [sheet, defaultWorksheetId]);

    const handleSelectChange = (newWorksheetId) => {
        setSelectedWorksheetId(newWorksheetId);

        const worksheet = details?.worksheets.find(ws => String(ws.id) === newWorksheetId);
        if (worksheet) {
            const newColumnTypes = {};
            worksheet.columns.forEach(colName => {
                const key = colName || `(empty_column_${Math.random()})`;
                newColumnTypes[key] = 'TEXT';
            });
            setColumnTypes(newColumnTypes);
        }
    };

    const handleSubmit = () => {
        if (selectedWorksheetId) {
            onInstall(sheet.id, parseInt(selectedWorksheetId, 10), columnTypes);
            onClose();
        } else {
            alert('Please select a worksheet to download.');
        }
    };

    const handleTypeChange = (columnName, newType) => {
        setColumnTypes(prevTypes => ({
            ...prevTypes,
            [columnName]: newType,
        }));
    };

    const selectedWorksheet = details?.worksheets.find(
        ws => String(ws.id) === selectedWorksheetId
    );

    return (
        <div className="modal-overlay" onClick={onClose}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                <h2>Settings for "{sheet.title}"</h2>

                {loading && <div className="loader">Loading details...</div>}
                {error && <div className="error-message">{error}</div>}

                {!loading && !error && details && (
                    <>
                        <div className="form-group">
                            <label htmlFor="worksheet-select">Select worksheet to import:</label>
                            <select
                                id="worksheet-select"
                                value={selectedWorksheetId}
                                onChange={(e) => handleSelectChange(e.target.value)}
                                disabled={!details.worksheets || details.worksheets.length === 0}
                            >
                                {details.worksheets?.map(ws => (
                                    <option key={ws.id} value={ws.id}>{ws.title}</option>
                                ))}
                            </select>
                        </div>

                        {selectedWorksheet && (
                            <div className="form-group">
                                <label>Columns in worksheet "{selectedWorksheet.title}":</label>
                                <div className='columns-list'>
                                    {selectedWorksheet.columns.map((col, index) => {
                                        const key = col || `(empty_column_${Math.random()})`;
                                        return (
                                            <div key={index} className="column-item">
                                                <span>{col || '(Empty Column)'}</span>
                                                <select
                                                    value={columnTypes[key] || 'TEXT'}
                                                    onChange={(e) => handleTypeChange(key, e.target.value)}
                                                >
                                                    {sqliteTypes.map(type => (
                                                        <option key={type} value={type}>{type}</option>
                                                    ))}
                                                </select>
                                            </div>
                                        )
                                    })}
                                </div>
                            </div>
                        )}

                        <div className="modal-actions">
                            <button onClick={onClose} className="cancel-btn">Cancel</button>
                            <button onClick={handleSubmit} disabled={!selectedWorksheetId}>
                                Download
                            </button>
                        </div>
                    </>
                )}
            </div>
        </div>
    );
};

export default DownloadModal;