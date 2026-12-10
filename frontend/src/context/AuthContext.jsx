
import { createContext, useState, useEffect } from "react";
import {
    loginUser,
    logoutUser,
    getCurrentUser
} from "../services/authService";

export const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {

    const [user, setUser] = useState(null);
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [loading, setLoading] = useState(true);

    // Store both tokens and update the in-memory user after successful login.
    const login = async (credentials) => {
        const response = await loginUser(credentials);

        const userData = response.data.user;
        const accessToken = response.data.tokens.access_token;
        const refreshTokenValue = response.data.tokens.refresh_token;

        localStorage.setItem("access_token", accessToken);
        localStorage.setItem("refresh_token", refreshTokenValue);

        setUser(userData);
        setIsAuthenticated(true);

        return userData;
    };

    // Revoke the session when possible, but always clear local auth state.
    const logout = async () => {
        const refreshTokenValue = localStorage.getItem("refresh_token");

        try {
            if (refreshTokenValue) {
                await logoutUser(refreshTokenValue);
            }
        } finally {
            localStorage.removeItem("access_token");
            localStorage.removeItem("refresh_token");

            setUser(null);
            setIsAuthenticated(false);
        }
    };

    // Validate saved credentials on startup before rendering protected content.
    useEffect(() => {
        const restoreSession = async () => {
            try {
                const accessToken = localStorage.getItem("access_token");
                const refreshTokenValue = localStorage.getItem("refresh_token");

                if (!accessToken && !refreshTokenValue) {
                    return;
                }

                const response = await getCurrentUser();

                setUser(response.data.user);
                setIsAuthenticated(true);

            } catch (error) {
                console.error("Session restoration failed:", error);

                localStorage.removeItem("access_token");
                localStorage.removeItem("refresh_token");

                setUser(null);
                setIsAuthenticated(false);

            } finally {
                setLoading(false);
            }
        };

        restoreSession();
    }, []);

    // Keep context state in sync when the API interceptor expires the session.
    useEffect(() => {
        const handleAuthLogout = () => {
            setUser(null);
            setIsAuthenticated(false);

            localStorage.removeItem("access_token");
            localStorage.removeItem("refresh_token");
        };

        window.addEventListener("auth:logout", handleAuthLogout);

        return () => {
            window.removeEventListener("auth:logout", handleAuthLogout);
        };
    }, []);

    return (
        <AuthContext.Provider
            value={{
                user,
                isAuthenticated,
                loading,
                login,
                logout
            }}
        >
            {children}
        </AuthContext.Provider>
    );
};
