import React, { useState, useEffect } from 'react';
import InstalledSheetItem from '../components/InstalledSheetItem';
import { authFetch } from '../api';

const InstalledSheetsPage = ({ onOpenEditModal, onNeedsRefresh, onInstall }) => {
    const [installed, setInstalled] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const fetchInstalled = async () => {
            try {
                setLoading(true);
                setError('');
                const response = await authFetch('/api/databases/installed');
                if (!response.ok) {
                    const errorText = await response.text();
                    throw new Error(`Server error: ${response.status} - ${errorText}`);
                }
                const data = await response.json();
                setInstalled(data);
            } catch (e) {
                setError(`Failed to load data: ${e.message}`);
            } finally {
                setLoading(false);
            }
        };
        fetchInstalled();
    }, [onNeedsRefresh]);

    const handleUpdate = async (item) => {
        if (!window.confirm(`Are you sure you want to update the data for the table '${item.custom_name || item.worksheet_title}' now?`)) {
            return;
        }
        try {
            const column_types = item.columns.reduce((acc, col) => {
                acc[col.name] = col.type;
                return acc;
            }, {});

            await onInstall(item.google_sheet_id, item.worksheet_id, column_types);

        } catch (err) {
            alert(`Update error: ${err.message}`);
        }
    };

    const handleDelete = async (sheetId, sheetName) => {
        if (window.confirm(`Are you sure you want to delete the table '${sheetName}'? This cannot be undone.`)) {
            try {
                const response = await authFetch(`/api/databases/${sheetId}`, { method: 'DELETE' });
                if (!response.ok && response.status !== 204) {
                    const errorText = await response.text();
                    throw new Error(`Server error: ${response.status}. ${errorText}`);
                }
                alert('Table deleted successfully.');
                onNeedsRefresh();
            } catch (err) {
                alert(`Deletion error: ${err.message}`);
            }
        }
    };

    if (loading) return <div className="loader">Loading...</div>;
    if (error) return <div className="error-message">{error}</div>;

    return (
        <div>
            {installed.length > 0 ? (
                installed.map(item => (
                    <InstalledSheetItem
                        key={item.id}
                        item={item}
                        onDelete={handleDelete}
                        onUpdate={handleUpdate}
                        onEdit={onOpenEditModal}
                    />
                ))
            ) : (
                <p>No tables have been downloaded yet.</p>
            )}
        </div>
    );
};

export default InstalledSheetsPage;