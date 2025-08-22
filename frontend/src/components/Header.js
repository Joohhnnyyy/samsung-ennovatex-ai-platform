import React from 'react';
import { Link } from 'react-router-dom';
import logo from '../assets/samsung-logo.svg';

const Header = () => {
  return (
    <header className="bg-white shadow-md">
      <div className="container mx-auto px-4 py-4 flex justify-between items-center">
        <div className="flex items-center">
          <Link to="/" className="flex items-center">
            <img src={logo} alt="Samsung Logo" className="h-8 w-auto mr-2" />
            <span className="text-samsung-blue font-bold text-xl">EnnovateX AI</span>
          </Link>
        </div>
        <nav>
          <ul className="flex space-x-6">
            <li>
              <Link to="/" className="text-samsung-darkgray hover:text-samsung-blue transition-colors duration-300">
                Home
              </Link>
            </li>
            <li>
              <Link to="/demo" className="text-samsung-darkgray hover:text-samsung-blue transition-colors duration-300">
                Demo
              </Link>
            </li>
            <li>
              <Link to="/performance" className="text-samsung-darkgray hover:text-samsung-blue transition-colors duration-300">
                Performance
              </Link>
            </li>
          </ul>
        </nav>
      </div>
    </header>
  );
};

export default Header;
