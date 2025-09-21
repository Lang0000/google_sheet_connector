import React, { useState, useEffect } from 'react';
import SheetItem from '../components/SheetItem';
import { authFetch } from '../api';

const AvailableSheetsPage = ({ onOpenModal, onNeedsRefresh }) => {
    const [sheets, setSheets] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const fetchSheets = async () => {
            try {
                setLoading(true);
                setError('');
                const response = await authFetch('/api/databases');
                if (!response.ok) {
                    throw new Error(`Server error: ${response.status}`);
                }
                const data = await response.json();
                setSheets(data);
            } catch (e) {
                setError(`Failed to load data: ${e.message}`);
            } finally {
                setLoading(false);
            }
        };
        fetchSheets();
    }, [onNeedsRefresh]);

    const handleUpdate = async (sheet) => {
    };

    const handleDelete = async (sheetId, sheetName) => {
        if (window.confirm(`Are you sure you want to delete the table '${sheetName}'?`)) {
            try {
                const response = await authFetch(`/api/databases/${sheetId}`, { method: 'DELETE' });
                if (response.status !== 204 && !response.ok) {
                    throw new Error('Failed to delete the table');
                }
                alert('Table deleted successfully.');
                onNeedsRefresh();
            } catch (err) {
                alert(err.message);
            }
        }
    };

    if (loading) return <div className="loader">Loading sheet list...</div>;
    if (error) return <div className="error-message">{error}</div>;

    return (
        <div>
            {sheets.length > 0 ? (
                sheets.map(sheet => (
                    <SheetItem
                        key={sheet.id}
                        sheet={sheet}
                        onOpenModal={onOpenModal}
                        onDelete={() => sheet.page[0] && handleDelete(sheet.page[0].id, sheet.page[0].custom_name || sheet.page[0].worksheet_title)}
                        onUpdate={handleUpdate}
                    />
                ))
            ) : (
                <p>No available sheets found. Make sure you have granted access to the service account.</p>
            )}
        </div>
    );
};

export default AvailableSheetsPage;