import React from 'react';

const GenericTable = ({ columns, data, isLoading }) => {
  if (isLoading) {
    return (
      <div className="text-center p-5 text-muted">
        <div className="spinner-border spinner-border-sm text-primary me-2" role="status"></div>
        Cargando datos del ORM...
      </div>
    );
  }

  if (!data || data.length === 0) {
    return <div className="text-center p-5 text-muted">No hay registros para mostrar.</div>;
  }

  return (
    <div className="table-responsive">
      <table className="table table-hover table-striped align-middle mb-0">
        <thead className="table-light">
          <tr>
            {columns.map((col, index) => (
              <th key={index} scope="col">{col.label}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((row, rowIndex) => (
            <tr key={rowIndex}>
              {columns.map((col, colIndex) => {
                const value = row[col.name];

                let displayValue = value;
                if (typeof value === 'boolean') {
                  displayValue = value ?
                    <span className="badge bg-success">Activo</span> :
                    <span className="badge bg-danger">Inactivo</span>;
                }

                return <td key={colIndex}>{displayValue}</td>;
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default GenericTable;