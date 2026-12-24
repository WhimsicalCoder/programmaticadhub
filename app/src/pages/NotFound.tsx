import { useLocation } from "react-router-dom";
import { useEffect } from "react";

const NotFound = () => {
  const location = useLocation();

  useEffect(() => {
    console.error("404 Error: User attempted to access non-existent route:", location.pathname);
  }, [location.pathname]);

  return (
    <>
      <div className="flex min-h-screen items-center justify-center bg-background">
        <div className="text-center">
          <h1 className="mb-4 text-4xl font-bold text-foreground">404 — Page Not Found</h1>
          <p className="mb-4 text-xl text-muted-foreground">Oops! This page doesn't exist.</p>
          <a href={import.meta.env.BASE_URL} className="text-primary underline hover:text-primary/80">
            Return to ProgrammaticAd Hub homepage
          </a>
        </div>
      </div>
    </>
  );
};

export default NotFound;
