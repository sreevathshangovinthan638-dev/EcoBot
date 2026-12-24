"""Exercise camera error handling with a virtual capture device and real validation photo."""
import unittest
from unittest.mock import patch,MagicMock
import cv2
from src.detect_waste import camera

class Preview(unittest.TestCase):
    def test_unavailable(self):
        with patch('src.detect_waste.load'),patch('cv2.VideoCapture') as factory,patch('cv2.destroyAllWindows'):
            cap=factory.return_value
            cap.isOpened.return_value=False
            with self.assertRaisesRegex(RuntimeError,'unavailable'): camera()
            cap.release.assert_called_once()

    def test_repeated_real_frame_then_disconnect(self):
        frame=cv2.imread('dataset/smoke/images/val/25.jpg')
        self.assertIsNotNone(frame)
        cap=MagicMock()
        cap.read.side_effect=[(True,frame.copy()),(True,frame.copy()),(False,None)]
        with patch('cv2.VideoCapture',return_value=cap),patch('cv2.imshow'),patch('cv2.waitKey',return_value=-1),patch('cv2.destroyAllWindows'),patch('src.detect_waste.record') as store:
            with self.assertRaisesRegex(RuntimeError,'disconnected'): camera()
            cap.release.assert_called_once()
            ids=[c.args[0] for c in store.call_args_list]
            self.assertTrue(ids)
            self.assertEqual(len(ids),len(set(ids)))

    def test_quit(self):
        cap=MagicMock()
        cap.read.return_value=(True,cv2.imread('dataset/smoke/images/val/25.jpg'))
        with patch('cv2.VideoCapture',return_value=cap),patch('cv2.imshow'),patch('cv2.waitKey',return_value=ord('q')),patch('cv2.destroyAllWindows'),patch('src.detect_waste.record'):
            camera()
            cap.release.assert_called_once()
