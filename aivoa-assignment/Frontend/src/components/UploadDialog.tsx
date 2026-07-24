export function UploadDialog() {
  return (
    <article className="panel summary-card">
      <p className="section-tag">Upload Dialog</p>
      <h2>Document intake</h2>
      <p>Upload a PDF or email file to let the document extraction tool populate the complaint state.</p>
      <div className="upload-actions">
        <button
          type="button"
          onClick={() => window.dispatchEvent(new Event('aivoa-open-upload'))}
        >
          Choose file
        </button>
      </div>
    </article>
  )
}
