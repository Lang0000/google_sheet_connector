import React, { useState, useRef, useEffect } from 'react';
import './SheetItem.css';

const SheetItem = ({ sheet, onOpenModal, onDelete, onUpdate }) => {
    const [menuOpen, setMenuOpen] = useState(false);
    const menuRef = useRef(null);

    useEffect(() => {
        const handleClickOutside = (event) => {
            if (menuRef.current && !menuRef.current.contains(event.target)) {
                setMenuOpen(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const handleDelete = () => {
        const installedSheet = sheet.page[0];
        if (installedSheet && window.confirm(`Are you sure you want to delete the table '${installedSheet.table_name}'?`)) {
            onDelete(installedSheet.table_name);
        }
    };

    const handleUpdate = () => {
        onUpdate(sheet);
        setMenuOpen(false);
    };

    return (
        <div className="sheet-item">
            <span className="status-icon" title={sheet.is_installed ? 'Downloaded' : 'Not Downloaded'}>
                {sheet.is_installed ? '✅' : '❌'}
            </span>
            <span className="sheet-title">{sheet.title}</span>
            <div className="menu-container" ref={menuRef}>
                <button className="menu-button" onClick={() => setMenuOpen(!menuOpen)}>⋮</button>
                {menuOpen && (
                    <div className="dropdown-menu">
                        <button onClick={() => onOpenModal(sheet)}>Download / Configure</button>
                        {sheet.is_installed && (
                            <>
                                <button onClick={handleUpdate}>Update Table</button>
                                <button onClick={handleDelete}>Delete from Files</button>
                            </>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
};

export default SheetItem;