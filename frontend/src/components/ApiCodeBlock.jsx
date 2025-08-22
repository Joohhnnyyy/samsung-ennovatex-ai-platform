import React from "react";

const ApiCodeBlock = ({ code }) => {
  return (
    <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto mb-4">
      <pre className="whitespace-pre-wrap text-sm leading-relaxed">
        <code>{code}</code>
      </pre>
    </div>
  );
};

export default ApiCodeBlock;