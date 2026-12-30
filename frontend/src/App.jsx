
import { useEffect, useState } from 'react'

function App() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const [invoices, setInvoices] = useState([])
  const [loadingInvoices, setLoadingInvoices] = useState(true)
  const [reviewerName, setReviewerName] = useState('')
  const [reviewNotes, setReviewNotes] = useState({})
  const [reviewingId, setReviewingId] = useState(null)
  const [reviewMessage, setReviewMessage] = useState('')

  const loadPendingInvoices = async () => {
    setLoadingInvoices(true)

    try {
      const response = await fetch('/api/invoices/pending')
      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'فشل تحميل الفواتير.')
      }

      setInvoices(data.invoices || [])
    } catch (err) {
      setReviewMessage(err.message)
    } finally {
      setLoadingInvoices(false)
    }
  }

  useEffect(() => {
    const timer = setTimeout(() => {
      loadPendingInvoices()
    }, 0)

    return () => clearTimeout(timer)
  }, [])

  const handleUpload = async (event) => {
    event.preventDefault()

    if (!file) {
      setError('من فضلك اختر ملف PDF أولاً.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch('/api/invoices/upload', {
        method: 'POST',
        body: formData,
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'حدث خطأ أثناء معالجة الفاتورة.')
      }

      setResult(data)
      await loadPendingInvoices()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const submitReview = async (invoiceId, decision) => {
    if (!reviewerName.trim()) {
      setReviewMessage('من فضلك اكتب اسم المراجع أولاً.')
      return
    }

    setReviewingId(invoiceId)
    setReviewMessage('')

    try {
      const response = await fetch(
        `/api/invoices/${encodeURIComponent(invoiceId)}/review`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            decision,
            reviewer_name: reviewerName.trim(),
            review_notes: reviewNotes[invoiceId] || null,
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'فشل إرسال قرار المراجعة.')
      }

      setReviewMessage(
        decision === 'approved'
          ? 'تم اعتماد الفاتورة بنجاح.'
          : 'تم رفض الفاتورة بنجاح.'
      )

      await loadPendingInvoices()
    } catch (err) {
      setReviewMessage(err.message)
    } finally {
      setReviewingId(null)
    }
  }

  const styles = {
    page: {
      minHeight: '100vh',
      background: '#f3f5f9',
      padding: '40px 20px',
      fontFamily: 'Arial, sans-serif',
      direction: 'rtl',
      color: '#1e293b',
    },
    container: {
      maxWidth: '850px',
      margin: '0 auto',
    },
    card: {
      background: '#fff',
      padding: '25px',
      borderRadius: '14px',
      boxShadow: '0 4px 20px rgba(0,0,0,0.05)',
      marginTop: '20px',
    },
    button: {
      padding: '12px 20px',
      background: '#2563eb',
      color: '#fff',
      border: 'none',
      borderRadius: '7px',
      cursor: 'pointer',
      marginTop: '15px',
    },
    input: {
      width: '100%',
      padding: '11px',
      border: '1px solid #cbd5e1',
      borderRadius: '7px',
      marginTop: '8px',
      marginBottom: '12px',
      color: '#1e293b',
      background: '#fff',
    },
    fieldLabel: {
      display: 'block',
      marginBottom: '8px',
      fontWeight: 'bold',
    },
    refreshButton: {
      display: 'block',
      marginTop: '10px',
      marginBottom: '20px',
    },
  }

  return (
    <main style={styles.page}>
      <div style={styles.container}>
        <header>
          <h1>AI Document Processing</h1>
          <p>نظام ذكي لاستخراج بيانات الفواتير والتحقق منها.</p>
        </header>

        <section style={styles.card}>
          <h2>رفع فاتورة جديدة</h2>

          <form onSubmit={handleUpload}>
            <input
              type="file"
              accept=".pdf,application/pdf"
              onChange={(event) => {
                setFile(event.target.files?.[0] || null)
                setResult(null)
                setError('')
              }}
              style={styles.input}
            />

            <button
              type="submit"
              disabled={loading}
              style={styles.button}
            >
              {loading ? 'جاري المعالجة...' : 'رفع ومعالجة الفاتورة'}
            </button>
          </form>

          {error && <p style={{ color: '#dc2626' }}>{error}</p>}

          {result && (
            <div>
              <h3>نتيجة المعالجة</h3>
              <p>الحالة: {result.status}</p>
              <p>رقم الفاتورة: {result.processing?.invoice_number || 'غير متاح'}</p>
              <p>المورد: {result.processing?.supplier_name || 'غير متاح'}</p>
              <p>
                الإجمالي: {result.processing?.total ?? 'غير متاح'}{' '}
                {result.processing?.currency || ''}
              </p>
            </div>
          )}
        </section>

        <section style={styles.card}>
          <h2>مراجعة الفواتير</h2>
          <p>الفواتير التي تحتاج إلى مراجعة بشرية.</p>

          <label style={styles.fieldLabel}>
            اسم المراجع
          </label>

          <input
            style={styles.input}
            value={reviewerName}
            onChange={(event) => setReviewerName(event.target.value)}
            placeholder="اكتب اسم الشخص المسؤول عن المراجعة"
          />

          {reviewMessage && (
            <p style={{ color: '#2563eb' }}>{reviewMessage}</p>
          )}

          <button
            type="button"
            onClick={loadPendingInvoices}
            style={{
              ...styles.button,
              ...styles.refreshButton,
            }}
            disabled={loadingInvoices}
          >
            تحديث قائمة الفواتير
          </button>

          {loadingInvoices ? (
            <p>جاري تحميل الفواتير...</p>
          ) : invoices.length === 0 ? (
            <p>لا توجد فواتير تنتظر المراجعة حالياً.</p>
          ) : (
            invoices.map((invoice) => (
              <article
                key={invoice.invoice_id}
                style={{
                  border: '1px solid #e2e8f0',
                  borderRadius: '10px',
                  padding: '18px',
                  marginTop: '18px',
                }}
              >
                <h3>فاتورة رقم: {invoice.invoice_number}</h3>

                <p>المورد: {invoice.supplier_name || '-'}</p>
                <p>العميل: {invoice.customer_name || '-'}</p>
                <p>التاريخ: {invoice.invoice_date || '-'}</p>
                <p>
                  الإجمالي: {invoice.total || '-'} {invoice.currency || ''}
                </p>
                <p>الحالة: {invoice.status}</p>
                <p>الملف: {invoice.original_filename || '-'}</p>

                {invoice.errors && (
                  <div>
                    <strong>أخطاء التحقق:</strong>
                    <pre>{JSON.stringify(invoice.errors, null, 2)}</pre>
                  </div>
                )}

                {invoice.warnings && (
                  <div>
                    <strong>ملاحظات التحقق:</strong>
                    <pre>{JSON.stringify(invoice.warnings, null, 2)}</pre>
                  </div>
                )}

                <label style={styles.fieldLabel}>
                  ملاحظات المراجع
                </label>

                <textarea
                  style={styles.input}
                  value={reviewNotes[invoice.invoice_id] || ''}
                  onChange={(event) =>
                    setReviewNotes((previous) => ({
                      ...previous,
                      [invoice.invoice_id]: event.target.value,
                    }))
                  }
                  placeholder="اكتب ملاحظاتك (اختياري)"
                  rows={3}
                />

                <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                  <button
                    type="button"
                    disabled={reviewingId !== null}
                    onClick={() =>
                      submitReview(invoice.invoice_id, 'approved')
                    }
                    style={{
                      ...styles.button,
                      background: '#15803d',
                    }}
                  >
                    {reviewingId === invoice.invoice_id
                      ? 'جاري الإرسال...'
                      : 'اعتماد'}
                  </button>

                  <button
                    type="button"
                    disabled={reviewingId !== null}
                    onClick={() =>
                      submitReview(invoice.invoice_id, 'rejected')
                    }
                    style={{
                      ...styles.button,
                      background: '#dc2626',
                    }}
                  >
                    رفض
                  </button>
                </div>
              </article>
            ))
          )}
        </section>
      </div>
    </main>
  )
}

export default App
