-- Docker only. The shared schema script stays usable on existing servers.
:r /schema.sql
USE master;
GO
IF SUSER_ID(N'bank_app') IS NULL
    CREATE LOGIN bank_app WITH PASSWORD = 'LocalBank!2026Demo';
GO

USE bank_management;
GO
IF USER_ID(N'bank_app') IS NULL
    CREATE USER bank_app FOR LOGIN bank_app;
GO
GRANT SELECT, INSERT, UPDATE, DELETE ON dbo.banks TO bank_app;
GO
