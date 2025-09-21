import React from 'react';
import './InstalledSheetItem.css';
import { FiTrash2, FiEdit, FiRefreshCw } from 'react-icons/fi';

const InstalledSheetItem = ({ item, onDelete, onUpdate, onEdit }) => {

    const formatDateTime = (isoString) => {
        if (!isoString) return 'N/A';
        const date = new Date(isoString);
        return date.toLocaleString('en-US', {
            year: 'numeric', month: '2-digit', day: '2-digit',
            hour: '2-digit', minute: '2-digit',
            timeZone: 'Europe/Kiev'
        });
    };

    return (
        <div className="installed-item">
            <div className="item-info">
                {/* Main title: custom name or worksheet title */}
                <span className="item-title">
                    {item.custom_name || item.worksheet_title}
                </span>
                {/* Subtitle: "Google Sheet Name - Worksheet Name" */}
                <span className="item-subtitle">
                    {`${item.sheet_title} - ${item.worksheet_title}`}
                </span>
            </div>

            <div className="item-status">
                <span>Last updated:</span>
                <span className="item-date">{formatDateTime(item.updated_at)}</span>
            </div>

            <div className="item-actions">
                <button
                    onClick={() => onUpdate(item)}
                    className="action-btn"
                    title="Update now"
                >
                    <FiRefreshCw />
                </button>
                <button
                    onClick={() => onEdit(item)}
                    className="action-btn"
                    title="Settings"
                >
                    <FiEdit />
                </button>
                <button
                    onClick={() => onDelete(item.id, item.custom_name || item.worksheet_title)}
                    className="action-btn delete-btn"
                    title="Delete"
                >
                    <FiTrash2 />
                </button>
            </div>
        </div>
    );
};

export default InstalledSheetItem;