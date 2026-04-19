"""
Excel Exporter - Exports scraped comments to professional Excel files.
Uses openpyxl for creating styled, multi-sheet Excel workbooks.
"""

import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter

from core.youtube_scraper import ScrapingResult, Comment, VideoInfo
from utils.helpers import format_number, format_date


class ExcelExporter:
    """
    Exports YouTube comments to a professionally styled Excel workbook.

    Creates three sheets:
    1. Video Info - Metadata about the video
    2. Comments - All top-level comments
    3. Replies - All reply comments
    """

    # Style constants
    HEADER_FILL = PatternFill(start_color="1e1b4b", end_color="1e1b4b", fill_type="solid")
    HEADER_FONT = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    TITLE_FONT = Font(name="Segoe UI", size=14, bold=True, color="7c3aed")
    SUBTITLE_FONT = Font(name="Segoe UI", size=11, color="666666")
    BODY_FONT = Font(name="Segoe UI", size=10, color="333333")
    LINK_FONT = Font(name="Segoe UI", size=10, color="3b82f6", underline="single")
    NUMBER_FONT = Font(name="Segoe UI", size=10, color="333333")

    EVEN_ROW_FILL = PatternFill(start_color="f8f9fa", end_color="f8f9fa", fill_type="solid")
    ODD_ROW_FILL = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    INFO_LABEL_FILL = PatternFill(start_color="ede9fe", end_color="ede9fe", fill_type="solid")
    INFO_VALUE_FILL = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

    THIN_BORDER = Border(
        left=Side(style='thin', color='e2e8f0'),
        right=Side(style='thin', color='e2e8f0'),
        top=Side(style='thin', color='e2e8f0'),
        bottom=Side(style='thin', color='e2e8f0'),
    )

    HEADER_BORDER = Border(
        left=Side(style='thin', color='312e81'),
        right=Side(style='thin', color='312e81'),
        top=Side(style='thin', color='312e81'),
        bottom=Side(style='medium', color='312e81'),
    )

    def __init__(self):
        self.wb = None

    def export(self, result: ScrapingResult, filepath: str) -> str:
        """
        Export scraping result to an Excel file.

        Args:
            result: ScrapingResult containing video info, comments, and replies
            filepath: Output file path (.xlsx)

        Returns:
            The actual filepath used (may be modified if file exists)
        """
        # Ensure .xlsx extension
        if not filepath.endswith('.xlsx'):
            filepath += '.xlsx'

        # Create workbook
        self.wb = Workbook()

        # Create sheets
        self._create_video_info_sheet(result)
        self._create_comments_sheet(result.comments, "Comments", "Komentar Utama")
        if result.replies:
            self._create_comments_sheet(result.replies, "Replies", "Balasan Komentar")

        # Create summary sheet
        self._create_summary_sheet(result)

        # Remove default sheet if still present
        if "Sheet" in self.wb.sheetnames:
            del self.wb["Sheet"]

        # Save
        self.wb.save(filepath)
        return filepath

    def _create_video_info_sheet(self, result: ScrapingResult):
        """Create the Video Info sheet with video metadata."""
        ws = self.wb.create_sheet("Video Info", 0)

        # Set column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 80

        # Title
        ws.merge_cells('A1:B1')
        title_cell = ws['A1']
        title_cell.value = "📊 YouTube Comment Scraper - Video Report"
        title_cell.font = self.TITLE_FONT
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 40

        # Subtitle
        ws.merge_cells('A2:B2')
        subtitle_cell = ws['A2']
        subtitle_cell.value = f"Generated on {datetime.now().strftime('%d %B %Y, %H:%M:%S')}"
        subtitle_cell.font = self.SUBTITLE_FONT
        subtitle_cell.alignment = Alignment(horizontal='center')
        ws.row_dimensions[2].height = 25

        # Empty row
        ws.row_dimensions[3].height = 10

        if result.video_info:
            info = result.video_info
            rows = [
                ("🎬 Video Title", info.title),
                ("📺 Channel", info.channel),
                ("🔗 Video URL", f"https://www.youtube.com/watch?v={info.video_id}"),
                ("📅 Published Date", format_date(info.published_at)),
                ("👁️ View Count", f"{info.view_count:,}"),
                ("👍 Like Count", f"{info.like_count:,}"),
                ("💬 Total Comments (API)", f"{info.comment_count:,}"),
                ("📝 Comments Scraped", f"{len(result.comments):,}"),
                ("↩️ Replies Scraped", f"{len(result.replies):,}"),
                ("📊 Total Scraped", f"{len(result.comments) + len(result.replies):,}"),
            ]

            for i, (label, value) in enumerate(rows):
                row_num = i + 4
                ws.row_dimensions[row_num].height = 28

                label_cell = ws.cell(row=row_num, column=1, value=label)
                label_cell.font = Font(name="Segoe UI", size=11, bold=True, color="4c1d95")
                label_cell.fill = self.INFO_LABEL_FILL
                label_cell.border = self.THIN_BORDER
                label_cell.alignment = Alignment(vertical='center', indent=1)

                value_cell = ws.cell(row=row_num, column=2, value=value)
                value_cell.font = self.BODY_FONT
                value_cell.fill = self.INFO_VALUE_FILL
                value_cell.border = self.THIN_BORDER
                value_cell.alignment = Alignment(vertical='center', wrap_text=True, indent=1)

                # Make URL clickable
                if "URL" in label:
                    value_cell.font = self.LINK_FONT
                    value_cell.hyperlink = value

        # Description section
        if result.video_info and result.video_info.description:
            desc_start = len(rows) + 5 if result.video_info else 5
            ws.merge_cells(f'A{desc_start}:B{desc_start}')
            desc_title = ws.cell(row=desc_start, column=1, value="📄 Video Description")
            desc_title.font = Font(name="Segoe UI", size=12, bold=True, color="4c1d95")
            desc_title.alignment = Alignment(vertical='center')
            ws.row_dimensions[desc_start].height = 30

            desc_row = desc_start + 1
            ws.merge_cells(f'A{desc_row}:B{desc_row}')
            desc_cell = ws.cell(row=desc_row, column=1, value=result.video_info.description[:2000])
            desc_cell.font = Font(name="Segoe UI", size=10, color="555555")
            desc_cell.alignment = Alignment(wrap_text=True, vertical='top')
            ws.row_dimensions[desc_row].height = 100

        # Freeze top row
        ws.freeze_panes = 'A3'

    def _create_comments_sheet(self, comments: list[Comment], sheet_name: str, title: str):
        """Create a comments sheet with all comment data."""
        ws = self.wb.create_sheet(sheet_name)

        # Headers
        headers = ["No", "Username", "Comment", "Likes", "Published Date", "Reply Count"]
        if sheet_name == "Replies":
            headers = ["No", "Username", "Reply", "Likes", "Published Date", "Parent ID"]

        # Column widths
        col_widths = [8, 25, 80, 10, 22, 15]

        for i, (header, width) in enumerate(zip(headers, col_widths), 1):
            col_letter = get_column_letter(i)
            ws.column_dimensions[col_letter].width = width

            cell = ws.cell(row=1, column=i, value=header)
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.border = self.HEADER_BORDER
            cell.alignment = Alignment(
                horizontal='center', vertical='center', wrap_text=True
            )

        ws.row_dimensions[1].height = 30

        # Data rows
        for idx, comment in enumerate(comments, 1):
            row_num = idx + 1
            fill = self.EVEN_ROW_FILL if idx % 2 == 0 else self.ODD_ROW_FILL

            last_col_value = comment.reply_count if not comment.is_reply else comment.parent_id

            row_data = [
                idx,
                comment.author,
                comment.text,
                comment.like_count,
                format_date(comment.published_at),
                last_col_value,
            ]

            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_num, column=col_idx, value=value)
                cell.font = self.BODY_FONT
                cell.fill = fill
                cell.border = self.THIN_BORDER

                if col_idx == 1:  # No
                    cell.alignment = Alignment(horizontal='center', vertical='top')
                elif col_idx == 3:  # Comment text
                    cell.alignment = Alignment(wrap_text=True, vertical='top')
                elif col_idx == 4:  # Likes
                    cell.alignment = Alignment(horizontal='center', vertical='top')
                    cell.font = Font(name="Segoe UI", size=10, color="e67e22")
                elif col_idx == 6 and not comment.is_reply:  # Reply count
                    cell.alignment = Alignment(horizontal='center', vertical='top')
                else:
                    cell.alignment = Alignment(vertical='top')

            # Auto row height based on comment length
            text_length = len(comment.text) if comment.text else 0
            if text_length > 200:
                ws.row_dimensions[row_num].height = 80
            elif text_length > 100:
                ws.row_dimensions[row_num].height = 50
            else:
                ws.row_dimensions[row_num].height = 25

        # Freeze header row
        ws.freeze_panes = 'A2'

        # Auto filter
        if comments:
            ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(comments) + 1}"

    def _create_summary_sheet(self, result: ScrapingResult):
        """Create a summary statistics sheet."""
        ws = self.wb.create_sheet("Summary")

        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20

        # Title
        ws.merge_cells('A1:B1')
        title_cell = ws['A1']
        title_cell.value = "📈 Scraping Summary"
        title_cell.font = self.TITLE_FONT
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 40

        ws.row_dimensions[2].height = 10

        # Summary stats
        stats = [
            ("Total Top-Level Comments", len(result.comments)),
            ("Total Replies", len(result.replies)),
            ("Grand Total", len(result.comments) + len(result.replies)),
        ]

        if result.comments:
            # Most liked comment
            most_liked = max(result.comments, key=lambda c: c.like_count)
            stats.extend([
                ("", ""),
                ("--- Top Commenters ---", ""),
            ])

            # Count comments per author
            author_counts = {}
            for c in result.comments + result.replies:
                author_counts[c.author] = author_counts.get(c.author, 0) + 1

            top_authors = sorted(author_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            for author, count in top_authors:
                stats.append((f"  {author}", count))

            stats.extend([
                ("", ""),
                ("--- Most Liked Comment ---", ""),
                ("Author", most_liked.author),
                ("Likes", most_liked.like_count),
                ("Comment", most_liked.text[:200]),
            ])

        for i, (label, value) in enumerate(stats):
            row_num = i + 3
            label_cell = ws.cell(row=row_num, column=1, value=label)
            label_cell.font = Font(name="Segoe UI", size=11,
                                   bold=("---" in str(label) or label and not label.startswith(" ")),
                                   color="4c1d95" if "---" in str(label) else "333333")
            label_cell.alignment = Alignment(vertical='center', indent=1)

            if value != "":
                value_cell = ws.cell(row=row_num, column=2, value=value)
                value_cell.font = Font(name="Segoe UI", size=11, color="333333")
                value_cell.alignment = Alignment(vertical='center', wrap_text=True)

        ws.freeze_panes = 'A3'
