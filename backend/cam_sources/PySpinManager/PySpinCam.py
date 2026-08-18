import PySpin
import cv2
import numpy as np


                     
class PySpinCam(object):
    def __init__(self, cam, manager, idx):
        if cam is None:
            raise ValueError('Camera is None or already in use.')
        self.cam = cam
        self.manager = manager
        self.idx = idx

        self.cam.Init()
        self.cam.TLStream.StreamBufferHandlingMode.SetValue(PySpin.StreamBufferHandlingMode_NewestOnly)
                                                                    
        print('Pixel format:', self.cam.PixelFormat.GetCurrentEntry().GetSymbolic())
        device_model = self.cam.DeviceModelName.ToString()
        print('Device model:', device_model)
                           
        print('Serial number:', self.cam.DeviceSerialNumber.ToString())
        if device_model == "Grasshopper3 GS3-U3-41C6C":
            print("Set ROI since Model is ", device_model)
            self.set_roi(224, 224, 1600, 1600)
                                            

                           
        self.cam.AcquisitionMode.SetValue(PySpin.AcquisitionMode_Continuous)

                               
                                                          
                                                           

                          
        self.cam.BeginAcquisition()
        self.isGrab = False
        self.isSoftwareTrigger = False

    def read(self):
        self.grab()
        ret, img = self.retrieve()
        return ret, img

    def grab(self):
        if self.isSoftwareTrigger:
            self.cam.TriggerSoftware()
        self.isGrab = True

    def retrieve(self):
        if not self.isGrab and self.isSoftwareTrigger:
            print('Call grab first')
            return False, np.array([])

        try:
            image_result = self.cam.GetNextImage(30)
        except PySpin.SpinnakerException as ex:
            print('Error: %s' % ex)
            return False, np.array([])

        if image_result.IsIncomplete():
            return False, np.array([])

                        
        img = image_result.GetNDArray()
                                                                                                      
                                                
        img = cv2.cvtColor(img, cv2.COLOR_BAYER_GR2BGR)                             
        image_result.Release()
        self.isGrab = False
        return True, img

                        
                              
                    

                                                                             
                                    
                                       

                           
                         

    def release(self):
        if self.cam is None:
            return
        if self.cam.IsStreaming():
            self.cam.EndAcquisition()
        self.cam.DeInit()
        self.cam = None
        self.manager.release_camera(self.idx)


                        
                        

                              
              
    def set_software_trigger(self):
        print('Set software trigger')
        self.cam.TriggerMode.SetValue(PySpin.TriggerMode_Off)
        self.cam.TriggerSource.SetValue(PySpin.TriggerSource_Software)
        self.cam.TriggerMode.SetValue(PySpin.TriggerMode_On)
        self.isSoftwareTrigger = True

                           
        self.cam.ExposureAuto.SetValue(PySpin.ExposureAuto_Once)

    def set_white_balance_ratio(self, val, select='Red'):
        if select == 'Red':
            self.cam.BalanceRatioSelector.SetValue(PySpin.BalanceRatioSelector_Red)
        elif select == 'Blue':
            self.cam.BalanceRatioSelector.SetValue(PySpin.BalanceRatioSelector_Blue)
        self.cam.BalanceRatio.SetValue(val)

    def set_frame_rate(self, fps):
        print('Set FPS:', fps)
        nodemap = self.cam.GetNodeMap()
        self.cam.TriggerMode.SetValue(PySpin.TriggerMode_Off)
        node = PySpin.CEnumerationPtr(nodemap.GetNode('AcquisitionFrameRateAuto'))
        if PySpin.IsAvailable(node) and PySpin.IsWritable(node):
            val = PySpin.CEnumEntryPtr(node.GetEntryByName("Off")).GetValue()                    
            node.SetIntValue(val)
            self.cam.AcquisitionFrameRate.SetValue(fps)
            self.isSoftwareTrigger = False
        else:
            print('Error setting fps:')

    def set_roi(self, offset_x, offset_y, width, height):
        print('Set ROI:{}, {}, {}, {}'.format(offset_x, offset_y, width, height))
        if self.cam.OffsetX.GetValue() < offset_x:
            self.cam.Width.SetValue(int(width / 32) * 32)
            self.cam.Height.SetValue(int(height / 2) * 2)
            self.cam.OffsetX.SetValue(offset_x)
            self.cam.OffsetY.SetValue(offset_y)
        else:
            self.cam.OffsetX.SetValue(offset_x)
            self.cam.OffsetY.SetValue(offset_y)
            self.cam.Width.SetValue(int(width / 32) * 32)
            self.cam.Height.SetValue(int(height / 2) * 2)


                                       
class PySpinMultiCam(object):
    def __init__(self):
        self.spincams = []

    def add_camera(self, spincam):
        self.spincams.append(spincam)

    def read(self):
        self.grab()
        ret, imgs = self.retrieve()
        return ret, imgs

    def grab(self):
        for it in self.spincams:
            it.grab()

    def retrieve(self):
        ret = True
        imgs = []
        for it in self.spincams:
            flag, img = it.retrieve()
            ret &= flag
            imgs.append(img)
        return ret, imgs

    def release(self):
        for it in self.spincams:
            it.release()

    def __del__(self):
        self.release()
