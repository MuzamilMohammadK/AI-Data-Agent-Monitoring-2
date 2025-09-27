import React from 'react';
import PivotTableUI from 'react-pivottable/PivotTableUI';
import 'react-pivottable/pivottable.css';
import TableRenderers from 'react-pivottable/TableRenderers';
import PlotlyRenderers from 'react-pivottable/PlotlyRenderers';

const PivotTable = ({ data }) => {
  return (
    <div>
      <h3>Interactive Pivot Table & Visualizations</h3>
      <PivotTableUI
        data={data}
        renderers={Object.assign({}, TableRenderers, PlotlyRenderers)}
        onChange={s => console.log(s)}
        {...{}}
      />
    </div>
  );
};

export default PivotTable;
