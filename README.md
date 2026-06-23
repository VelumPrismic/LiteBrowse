# LiteBrowse

A web-based interactive SQLite database explorer. Upload `.db` / `.sqlite` / `.sqlite3` files and browse, search, sort, edit, and delete rows through a dark-themed browser UI.

## Technologies Used

- `Python 3.14`
- `FastAPI`
- `SQLite`
- `Jinja2`
- `Uvicorn`

## Features

Here's what you can do with this app:

- **Upload SQLite Databases**: Drag-and-drop or browse to upload database files with automatic format validation (extension check + SQLite magic byte verification).

- **Browse Tables**: View all tables inside a database with live row counts.

- **Table Data Viewer**: Paginated table view (100 rows per page) with cross-column text search and clickable column headers for ascending/descending sort.

- **Inline Row Editing**: Edit individual rows through a modal form that fetches current data via a JSON API and lets you modify non-PK columns.

- **Row Deletion**: Remove individual rows with a confirmation modal dialog.

- **Database Management**: Remove previously uploaded databases from the UI with a confirmation modal, which deletes the file from disk.

- **Database Download**: Download any uploaded SQLite file directly from the browser.

## What I Learned

### FastAPI & Python Web Development

- **File Upload Handling**: Validating file extensions and SQLite magic bytes, generating unique filenames with UUID prefixes to avoid collisions.
- **Dynamic Route Design**: Building parameterized routes for database browsing (`/browse/{db_id}`) and table exploration (`/browse/{db_id}/{table_name}`).
- **Form Processing**: Handling both multipart uploads and POST form data for edit and delete operations.

### SQLite Integration

- **Dynamic Schema Inspection**: Querying `sqlite_master` to discover tables and `PRAGMA table_info` for column metadata, primary keys, and data types at runtime.
- **Pagination & Search**: Building dynamic parameterized SQL queries with `LIMIT`/`OFFSET` for pagination and `LIKE`-based cross-column search.
- **Thread Safety**: Using separate connections per request since SQLite is not designed for concurrent writes from a single connection.

### Frontend UX

- **Vanilla JavaScript Modals**: Building edit, delete, and confirmation dialogs without any framework -- using CSS classes, event delegation, and backdrop click-to-close.
- **Dark Theme Design**: Custom CSS with monospace typography, film grain overlay, smooth animations (`fadeIn`, `slideDown`, `pulse`), and responsive layout.
- **Drag-and-Drop Upload**: Native HTML5 drag-and-drop with visual feedback and a pulsing border animation.

## Running the Project

To run the project in your local environment, follow these steps:

1. Clone the repository to your local machine.
2. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Start the server:
   ```
   python main.py
   ```
4. Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.
