import React from "react";
import { Link } from "react-router-dom";

function LOGO() {
  return (
    <Link to="/" className="flex shrink-0 items-center">
      <img
        src="/Velora4.png"
        alt="VELORA"
        className="h-16 w-auto object-contain"
      />
    </Link>
  );
}

export default LOGO;