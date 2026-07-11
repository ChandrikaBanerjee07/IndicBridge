import { jsPDF } from 'jspdf'
import { Document, Packer, Paragraph, TextRun } from 'docx'
import { downloadBlob, downloadTextFile } from './download'

interface ExportPayload {
  sourceText: string
  translatedText: string
  sourceLanguage: string
  targetLanguage: string
}

export function exportAsTxt(payload: ExportPayload): void {
  downloadTextFile(
    'translation.txt',
    `Source (${payload.sourceLanguage}):\n${payload.sourceText}\n\nTranslation (${payload.targetLanguage}):\n${payload.translatedText}`,
  )
}

export function exportAsCsv(payload: ExportPayload): void {
  const escape = (value: string) => `"${value.replace(/"/g, '""')}"`
  const csv = [
    'source_language,target_language,source_text,translated_text',
    [payload.sourceLanguage, payload.targetLanguage, payload.sourceText, payload.translatedText]
      .map(escape)
      .join(','),
  ].join('\n')
  downloadTextFile('translation.csv', csv)
}

export function exportAsPdf(payload: ExportPayload): void {
  const doc = new jsPDF()
  const marginX = 15
  let y = 20

  doc.setFontSize(14)
  doc.text('IndicBridge Translation', marginX, y)
  y += 12

  doc.setFontSize(10)
  doc.text(`Source (${payload.sourceLanguage}):`, marginX, y)
  y += 7
  const sourceLines = doc.splitTextToSize(payload.sourceText, 180)
  doc.text(sourceLines, marginX, y)
  y += sourceLines.length * 6 + 8

  doc.text(`Translation (${payload.targetLanguage}):`, marginX, y)
  y += 7
  const translatedLines = doc.splitTextToSize(payload.translatedText, 180)
  doc.text(translatedLines, marginX, y)

  doc.save('translation.pdf')
}

export async function exportAsDocx(payload: ExportPayload): Promise<void> {
  const doc = new Document({
    sections: [
      {
        children: [
          new Paragraph({ children: [new TextRun({ text: 'IndicBridge Translation', bold: true, size: 32 })] }),
          new Paragraph({ text: '' }),
          new Paragraph({ children: [new TextRun({ text: `Source (${payload.sourceLanguage}):`, bold: true })] }),
          new Paragraph({ text: payload.sourceText }),
          new Paragraph({ text: '' }),
          new Paragraph({ children: [new TextRun({ text: `Translation (${payload.targetLanguage}):`, bold: true })] }),
          new Paragraph({ text: payload.translatedText }),
        ],
      },
    ],
  })

  const blob = await Packer.toBlob(doc)
  downloadBlob('translation.docx', blob)
}
