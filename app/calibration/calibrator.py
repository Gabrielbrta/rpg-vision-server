import cv2
import numpy as np

class GridCalibrator:
    """
    Simplified calibrator based on project memory.
    Provides grid detection, cell change detection and color identification.
    """
    def __init__(self, config):
        self.config = config
        self.grid_points = []
        self.cell_size = config.get('grid', {}).get('cell_size', 100)

    def detect_grid_lines(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 100, 200)
        lines = cv2.HoughLinesP(edges, rho=1, theta=np.pi/180, threshold=50, minLineLength=100, maxLineGap=10)
        if lines is None:
            return []
        horizontal = []
        vertical = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            if abs(y2 - y1) < 10:
                horizontal.append(y1)
            elif abs(x2 - x1) < 10:
                vertical.append(x1)
        horizontal = self._cluster_lines(horizontal, threshold=20)
        vertical = self._cluster_lines(vertical, threshold=20)
        grid_points = []
        for y in horizontal:
            for x in vertical:
                grid_points.append((x, y))
        self.grid_points = grid_points
        return grid_points

    def _cluster_lines(self, lines, threshold=20):
        if not lines:
            return []
        lines = sorted(lines)
        clusters = [[lines[0]]]
        for line in lines[1:]:
            if line - clusters[-1][-1] < threshold:
                clusters[-1].append(line)
            else:
                clusters.append([line])
        return [int(np.mean(cluster)) for cluster in clusters]

    def detect_cell_changes(self, prev_frame, curr_frame):
        diff = cv2.absdiff(prev_frame, curr_frame)
        gray_diff = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray_diff, 30, 255, cv2.THRESH_BINARY)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (10, 10))
        dilated = cv2.dilate(binary, kernel, iterations=2)
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        changed_cells = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            cell_x = x // self.cell_size
            cell_y = y // self.cell_size
            if (cell_x, cell_y) not in changed_cells:
                changed_cells.append((cell_x, cell_y))
        return changed_cells

    def identify_color(self, cell_region):
        small = cv2.resize(cell_region, (50, 50))
        pixels = small.reshape(-1, 3).astype(np.float32)
        _, _, centers = cv2.kmeans(pixels, k=3, criteria=(cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0), attempts=10, flags=cv2.KMEANS_RANDOM_CENTERS)
        dominant_color = centers[0].astype(int)
        b, g, r = dominant_color
        hsv_region = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        red_lower = np.array([0, 100, 100])
        red_upper = np.array([10, 255, 255])
        blue_lower = np.array([100, 100, 100])
        blue_upper = np.array([130, 255, 255])
        red_mask = cv2.inRange(hsv_region, red_lower, red_upper)
        blue_mask = cv2.inRange(hsv_region, blue_lower, blue_upper)
        red_count = cv2.countNonZero(red_mask)
        blue_count = cv2.countNonZero(blue_mask)
        if red_count > blue_count and red_count > 100:
            return "fire"
        elif blue_count > 100:
            return "ice"
        elif (b + g + r) / 3 < 100:
            return "obstacle"
        else:
            return "piece"
