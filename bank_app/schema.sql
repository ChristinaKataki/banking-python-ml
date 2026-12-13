-- Run with sqlcmd -b or SQL Server Management Studio.
-- Create only missing objects so rerunning setup preserves existing banks.
USE master;
GO

IF DB_ID(N'bank_management') IS NULL
    CREATE DATABASE bank_management;
GO

USE bank_management;
GO

-- Some editors continue executing batches after a failed USE statement.
IF DB_NAME() <> N'bank_management'
    THROW 50001, 'Select bank_management before creating the banks table.', 1;

IF OBJECT_ID(N'dbo.banks', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.banks (
        id INT IDENTITY(1,1) PRIMARY KEY,
        name NVARCHAR(150) NOT NULL,
        location NVARCHAR(255) NOT NULL,

        -- LEN ignores trailing spaces, so space-only values also fail.
        CONSTRAINT CK_banks_name_not_blank CHECK (LEN(name) > 0),
        CONSTRAINT CK_banks_location_not_blank CHECK (LEN(location) > 0)
    );
END;
GO
