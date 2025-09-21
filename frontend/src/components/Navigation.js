import React from 'react';
import { NavLink } from 'react-router-dom';
import './Navigation.css';

const Navigation = () => {
    return (
        <nav className="main-nav">
            <NavLink to="/" end>Available Sheets</NavLink>
            <NavLink to="/installed">Installed Sheets</NavLink>
        </nav>
    );
};

export default Navigation;