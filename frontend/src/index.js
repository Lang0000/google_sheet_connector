import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css'; // Зазвичай тут глобальні стилі, якщо вони є
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
    // <React.StrictMode>
    <App />
    // </React.StrictMode>
);
