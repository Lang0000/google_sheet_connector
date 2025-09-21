import React, { useState } from 'react';
import './EditSettingsModal.css';

const getInitialSchedule = (item) => {
    if (item.update_schedule && typeof item.update_schedule === 'object' && 'enabled' in item.update_schedule) {
        return item.update_schedule;
    }
    return {
        enabled: false,
        interval: 1,
        unit: 'days'
    };
};

const EditSettingsModal = ({ item, onClose, onSave }) => {
    const [customName, setCustomName] = useState(item.custom_name || '');
    const [deleteAt, setDeleteAt] = useState(item.delete_at || '');
    const [schedule, setSchedule] = useState(getInitialSchedule(item));

    const handleScheduleChange = (field, value) => {
        setSchedule(prev => ({ ...prev, [field]: value }));
    };

    const handleSave = () => {
        onSave(item.id, {
            custom_name: customName || null,
            delete_at: deleteAt || null,
            update_schedule: schedule,
        });
        onClose();
    };

    return (
        <div className="modal-overlay" onClick={onClose}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                <h2>Settings for "{item.custom_name || item.worksheet_title}"</h2>

                <div className="form-group">
                    <label htmlFor="custom-name">Custom Name</label>
                    <input
                        id="custom-name" type="text" value={customName}
                        onChange={(e) => setCustomName(e.target.value)}
                        placeholder="If empty, the worksheet name will be used"
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="delete-at">Delete automatically at the end of the day</label>
                    <input
                        id="delete-at" type="date" value={deleteAt}
                        onChange={(e) => setDeleteAt(e.target.value)}
                    />
                </div>

                <div className="form-group schedule-group">
                    <div className="schedule-header">
                        <label>Automatic Update</label>
                        <label className="switch">
                            <input
                                type="checkbox"
                                checked={schedule.enabled}
                                onChange={(e) => handleScheduleChange('enabled', e.target.checked)}
                            />
                            <span className="slider round"></span>
                        </label>
                    </div>

                    {schedule.enabled && (
                        <div className="schedule-controls">
                            <span>Every</span>
                            <input
                                type="number" min="1"
                                value={schedule.interval}
                                onChange={(e) => handleScheduleChange('interval', parseInt(e.target.value, 10) || 1)}
                            />
                            <select
                                value={schedule.unit}
                                onChange={(e) => handleScheduleChange('unit', e.target.value)}
                            >
                                <option value="hours">hours</option>
                                <option value="days">days</option>
                                <option value="weeks">weeks</option>
                                <option value="months">months</option>
                            </select>
                        </div>
                    )}
                </div>

                <div className="modal-actions">
                    <button onClick={onClose} className="cancel-btn">Cancel</button>
                    <button onClick={handleSave}>Save</button>
                </div>
            </div>
        </div>
    );
};

export default EditSettingsModal;