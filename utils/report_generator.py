"""
PDF Report Generator for DeepFake Detection Results
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
from io import BytesIO
import numpy as np
from PIL import Image


def generate_image_report(
    filename: str,
    prediction: str,
    confidence: float,
    real_prob: float,
    fake_prob: float,
    processing_time: float,
    image_dimensions: tuple = None,
    model_name: str = "EfficientNet-B0"
) -> BytesIO:
    """
    Generate a professional PDF report for image analysis
    
    Args:
        filename: Uploaded image filename
        prediction: REAL or FAKE
        confidence: Confidence percentage
        real_prob: Real probability
        fake_prob: Fake probability
        processing_time: Processing time in seconds
        image_dimensions: (width, height) tuple
        model_name: Name of the model used
    
    Returns:
        BytesIO object containing the PDF
    """
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CustomTitle',
                             parent=styles['Heading1'],
                             fontSize=24,
                             textColor=colors.HexColor('#667eea'),
                             spaceAfter=30,
                             alignment=TA_CENTER,
                             fontName='Helvetica-Bold'))
    
    styles.add(ParagraphStyle(name='CustomHeading',
                             parent=styles['Heading2'],
                             fontSize=16,
                             textColor=colors.HexColor('#667eea'),
                             spaceAfter=12,
                             spaceBefore=12,
                             fontName='Helvetica-Bold'))
    
    styles.add(ParagraphStyle(name='CustomBody',
                             parent=styles['BodyText'],
                             fontSize=11,
                             leading=14,
                             spaceAfter=12))
    
    # Title
    title = Paragraph("DeepFake Detection System", styles['CustomTitle'])
    elements.append(title)
    
    subtitle = Paragraph("Image Analysis Report", styles['Heading2'])
    subtitle.alignment = TA_CENTER
    elements.append(subtitle)
    
    elements.append(Spacer(1, 0.3*inch))
    
    # Report metadata
    report_date = datetime.now().strftime("%B %d, %Y %I:%M %p")
    metadata_text = f"<b>Report Generated:</b> {report_date}"
    elements.append(Paragraph(metadata_text, styles['CustomBody']))
    
    elements.append(Spacer(1, 0.2*inch))
    
    # File Information Section
    elements.append(Paragraph("File Information", styles['CustomHeading']))
    
    file_data = [
        ['Filename:', filename],
        ['File Type:', 'Image'],
    ]
    
    if image_dimensions:
        file_data.append(['Dimensions:', f'{image_dimensions[0]} x {image_dimensions[1]} pixels'])
    
    file_table = Table(file_data, colWidths=[2*inch, 4*inch])
    file_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))
    
    elements.append(file_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Detection Results Section
    elements.append(Paragraph("Detection Results", styles['CustomHeading']))
    
    # Prediction badge color
    pred_color = colors.HexColor('#38ef7d') if prediction == 'REAL' else colors.HexColor('#f45c43')
    
    result_data = [
        ['Prediction:', prediction],
        ['Confidence:', f'{confidence:.2f}%'],
        ['Real Probability:', f'{real_prob:.2f}%'],
        ['Fake Probability:', f'{fake_prob:.2f}%'],
        ['Processing Time:', f'{processing_time:.3f} seconds']
    ]
    
    result_table = Table(result_data, colWidths=[2*inch, 4*inch])
    result_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('BACKGROUND', (1, 0), (1, 0), pred_color),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('TEXTCOLOR', (1, 0), (1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))
    
    elements.append(result_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Model Information Section
    elements.append(Paragraph("Model Information", styles['CustomHeading']))
    
    model_data = [
        ['Model Architecture:', model_name],
        ['Framework:', 'PyTorch'],
        ['Input Size:', '224 x 224 pixels'],
        ['Output Classes:', 'Binary (Real / Fake)'],
        ['Inference Device:', 'CPU']
    ]
    
    model_table = Table(model_data, colWidths=[2*inch, 4*inch])
    model_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))
    
    elements.append(model_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Interpretation Section
    elements.append(Paragraph("Interpretation", styles['CustomHeading']))
    
    if prediction == 'REAL':
        interpretation = """
        The AI model has classified this image as <b>AUTHENTIC</b>. This means the model detected 
        no significant signs of manipulation or synthesis. The image shows characteristics 
        consistent with genuine, unaltered media.
        """
    else:
        interpretation = """
        The AI model has classified this image as <b>POTENTIALLY MANIPULATED</b>. This means the model 
        detected patterns consistent with deepfake generation or digital manipulation. The image 
        may have been synthetically generated or significantly altered.
        """
    
    elements.append(Paragraph(interpretation, styles['CustomBody']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Disclaimer Section
    elements.append(Paragraph("Important Disclaimer", styles['CustomHeading']))
    
    disclaimer = """
    This analysis is provided by an AI system and should not be considered definitive proof of 
    authenticity or manipulation. AI models can make errors, and their predictions should be used 
    as one tool among many when assessing media authenticity. For critical decisions, always seek 
    expert human verification and use multiple detection methods. The confidence scores represent 
    the model's certainty, not absolute truth.
    """
    
    disclaimer_para = Paragraph(disclaimer, styles['CustomBody'])
    elements.append(disclaimer_para)
    
    elements.append(Spacer(1, 0.3*inch))
    
    # Footer
    footer_text = "Generated by DeepFake Detection System | AI-Powered Media Analysis"
    footer = Paragraph(footer_text, styles['Normal'])
    footer.alignment = TA_CENTER
    elements.append(footer)
    
    # Build PDF
    doc.build(elements)
    
    buffer.seek(0)
    return buffer


def generate_video_report(
    filename: str,
    prediction: str,
    confidence: float,
    real_prob: float,
    fake_prob: float,
    total_frames: int,
    analyzed_frames: int,
    detected_faces: int,
    real_frames: int,
    fake_frames: int,
    fps: int,
    duration: float,
    processing_time: float,
    suspicious_timestamps: list = None,
    model_name: str = "EfficientNet-B0"
) -> BytesIO:
    """
    Generate a professional PDF report for video analysis
    
    Args:
        filename: Uploaded video filename
        prediction: REAL or FAKE
        confidence: Confidence percentage
        real_prob: Real probability
        fake_prob: Fake probability
        total_frames: Total frames in video
        analyzed_frames: Number of frames analyzed
        detected_faces: Number of faces detected
        real_frames: Count of real frames
        fake_frames: Count of fake frames
        fps: Frames per second
        duration: Video duration in seconds
        processing_time: Processing time in seconds
        suspicious_timestamps: List of suspicious frame timestamps
        model_name: Name of the model used
    
    Returns:
        BytesIO object containing the PDF
    """
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CustomTitle',
                             parent=styles['Heading1'],
                             fontSize=24,
                             textColor=colors.HexColor('#667eea'),
                             spaceAfter=30,
                             alignment=TA_CENTER,
                             fontName='Helvetica-Bold'))
    
    styles.add(ParagraphStyle(name='CustomHeading',
                             parent=styles['Heading2'],
                             fontSize=16,
                             textColor=colors.HexColor('#667eea'),
                             spaceAfter=12,
                             spaceBefore=12,
                             fontName='Helvetica-Bold'))
    
    styles.add(ParagraphStyle(name='CustomBody',
                             parent=styles['BodyText'],
                             fontSize=11,
                             leading=14,
                             spaceAfter=12))
    
    # Title
    title = Paragraph("DeepFake Detection System", styles['CustomTitle'])
    elements.append(title)
    
    subtitle = Paragraph("Video Analysis Report", styles['Heading2'])
    subtitle.alignment = TA_CENTER
    elements.append(subtitle)
    
    elements.append(Spacer(1, 0.3*inch))
    
    # Report metadata
    report_date = datetime.now().strftime("%B %d, %Y %I:%M %p")
    metadata_text = f"<b>Report Generated:</b> {report_date}"
    elements.append(Paragraph(metadata_text, styles['CustomBody']))
    
    elements.append(Spacer(1, 0.2*inch))
    
    # File Information
    elements.append(Paragraph("Video Information", styles['CustomHeading']))
    
    file_data = [
        ['Filename:', filename],
        ['File Type:', 'Video'],
        ['Duration:', f'{duration:.2f} seconds'],
        ['FPS:', str(fps)],
        ['Total Frames:', f'{total_frames:,}']
    ]
    
    file_table = Table(file_data, colWidths=[2*inch, 4*inch])
    file_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))
    
    elements.append(file_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Analysis Summary
    elements.append(Paragraph("Analysis Summary", styles['CustomHeading']))
    
    analysis_data = [
        ['Frames Analyzed:', f'{analyzed_frames:,}'],
        ['Faces Detected:', f'{detected_faces:,}'],
        ['Real Frames:', f'{real_frames:,}'],
        ['Fake Frames:', f'{fake_frames:,}'],
        ['Processing Time:', f'{processing_time:.2f} seconds']
    ]
    
    analysis_table = Table(analysis_data, colWidths=[2*inch, 4*inch])
    analysis_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))
    
    elements.append(analysis_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Detection Results
    elements.append(Paragraph("Detection Results", styles['CustomHeading']))
    
    pred_color = colors.HexColor('#38ef7d') if prediction == 'REAL' else colors.HexColor('#f45c43')
    
    result_data = [
        ['Overall Prediction:', prediction],
        ['Confidence:', f'{confidence:.2f}%'],
        ['Real Probability:', f'{real_prob:.2f}%'],
        ['Fake Probability:', f'{fake_prob:.2f}%']
    ]
    
    result_table = Table(result_data, colWidths=[2*inch, 4*inch])
    result_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('BACKGROUND', (1, 0), (1, 0), pred_color),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('TEXTCOLOR', (1, 0), (1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))
    
    elements.append(result_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Suspicious Timestamps
    if suspicious_timestamps and len(suspicious_timestamps) > 0:
        elements.append(Paragraph("Suspicious Timestamps", styles['CustomHeading']))
        
        elements.append(Paragraph(
            f"<b>{len(suspicious_timestamps)}</b> frames were classified as potentially manipulated:",
            styles['CustomBody']
        ))
        
        # Create table for timestamps
        timestamp_data = [['Frame', 'Timestamp', 'Confidence']]
        for ts in suspicious_timestamps[:10]:  # Limit to first 10
            timestamp_data.append([
                str(ts.get('frame', 'N/A')),
                f"{ts.get('timestamp', 0):.2f}s",
                f"{ts.get('confidence', 0)*100:.2f}%"
            ])
        
        ts_table = Table(timestamp_data, colWidths=[1.5*inch, 2*inch, 2.5*inch])
        ts_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
        ]))
        
        elements.append(ts_table)
        elements.append(Spacer(1, 0.2*inch))
        
        if len(suspicious_timestamps) > 10:
            elements.append(Paragraph(
                f"<i>Note: Showing first 10 of {len(suspicious_timestamps)} suspicious frames.</i>",
                styles['CustomBody']
            ))
    
    elements.append(Spacer(1, 0.3*inch))
    
    # Interpretation
    elements.append(Paragraph("Interpretation", styles['CustomHeading']))
    
    if prediction == 'REAL':
        interpretation = f"""
        Based on the analysis of <b>{analyzed_frames:,}</b> frames with <b>{detected_faces:,}</b> detected faces, 
        the AI model classifies this video as <b>AUTHENTIC</b>. The majority of analyzed frames 
        ({real_frames} out of {analyzed_frames}) showed no significant signs of manipulation.
        """
    else:
        interpretation = f"""
        Based on the analysis of <b>{analyzed_frames:,}</b> frames with <b>{detected_faces:,}</b> detected faces, 
        the AI model classifies this video as <b>POTENTIALLY MANIPULATED</b>. A significant number 
        of frames ({fake_frames} out of {analyzed_frames}) showed patterns consistent with deepfake 
        generation or digital manipulation.
        """
    
    elements.append(Paragraph(interpretation, styles['CustomBody']))
    
    # Disclaimer
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph("Important Limitations & Disclaimer", styles['CustomHeading']))
    
    disclaimer = """
    This video analysis is provided by an AI system and should not be considered definitive proof. 
    <b>Limitations:</b> (1) Only a subset of frames were analyzed due to computational constraints. 
    (2) Face detection may miss some faces or fail in poor lighting. (3) The model may produce false 
    positives or false negatives. (4) Sophisticated deepfakes may evade detection. 
    <b>Recommendation:</b> Use this analysis as one tool among many. For critical decisions, seek 
    expert forensic analysis and use multiple detection methods.
    """
    
    elements.append(Paragraph(disclaimer, styles['CustomBody']))
    
    elements.append(Spacer(1, 0.3*inch))
    
    # Footer
    footer_text = "Generated by DeepFake Detection System | AI-Powered Media Analysis"
    footer = Paragraph(footer_text, styles['Normal'])
    footer.alignment = TA_CENTER
    elements.append(footer)
    
    # Build PDF
    doc.build(elements)
    
    buffer.seek(0)
    return buffer
