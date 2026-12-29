import { NavLink } from "react-router-dom";

function Sidebar() {
  return (
    <aside className="sidebar">

      <div className="sidebar-brand">
        <div className="brand-icon">M</div>
        <div>
          <h2>Medicare Research</h2>
          {/* <p>Medicare Research</p> */}
        </div>
      </div>

      <nav className="sidebar-nav">

        <NavLink
          to="/"
          end
          className={({ isActive }) =>
            isActive ? "nav-link active" : "nav-link"
          }
        >
          <span>⌂</span>
          Home
        </NavLink>

        <NavLink to="/history" className={({ isActive }) =>
            isActive ? "nav-link active" : "nav-link" }>
      <span>◷</span>
      History
    </NavLink>

        <NavLink
          to="/about"
          className={({ isActive }) =>
            isActive ? "nav-link active" : "nav-link"
          }
        >
          <span>ⓘ</span>
          About
        </NavLink>

      </nav>

      <div className="sidebar-footer">
        <p>AI-powered Medicare research</p>
      </div>

    </aside>
  );
}

export default Sidebar;
