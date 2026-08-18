"""
Camera Source Abstraction Guide and Examples

This document shows how to use the generalized CameraSource interface with
different backends (PySpin, OpenCV) and how to add custom sources.
"""

                                                                              
             
                                                                              

                                                    
                                                  
from PySpinManager import PySpinManager
from PySpinCameraSource import PySpinCameraSource
from routers.ws import set_camera_source

                   
manager = PySpinManager()
pyspin_source = PySpinCameraSource(manager, camera_index=0)

                             
pyspin_source.configure(
    fps=20,
    roi=(224, 224, 1600, 1600),                
    white_balance={'Red': 1.18, 'Blue': 1.46}
)

                                             
set_camera_source(pyspin_source)

                                                        


                                                                              
                                           
                                                                              
from OpenCVCameraSource import OpenCVCameraSource
from routers.ws import set_camera_source

                                      
opencv_source = OpenCVCameraSource(0)

                             
opencv_source.configure(
    fps=20,
    width=1920,
    height=1200,
    brightness=128,
    contrast=64,
    autofocus=1
)

                      
set_camera_source(opencv_source)


                                                                              
                                                   
                                                  
from OpenCVCameraSource import OpenCVCameraSource
from routers.ws import set_camera_source

                                       
video_source = OpenCVCameraSource("path/to/video.mp4")

                      
video_source.configure(fps=20)

set_camera_source(video_source)


                                                                              
                                                          
                                                             
from OpenCVCameraSource import OpenCVCameraSource
from routers.ws import set_camera_source

                              
rtsp_url = "rtsp://admin:password@192.168.1.100:554/stream"
rtsp_source = OpenCVCameraSource(rtsp_url)

set_camera_source(rtsp_source)


                                                                              
                                                                  
                                                                    
from CameraSource import DummyCameraSource
from routers.ws import set_camera_source

                              
dummy_source = DummyCameraSource(width=1920, height=1200, fps=20)

set_camera_source(dummy_source)


                                                                              
                                          
                                            
import numpy as np
from CameraSource import CameraSource

class MyCustomCameraSource(CameraSource):
    """
    Example custom camera source.
    Could read from a USB image acquisition device, a custom Python library,
    or any other video stream source.
    """
    
    def __init__(self, config=None):
        self.config = config or {}
                                                      
        print("Custom camera source initialized")
        self.frame_counter = 0
    
    def read(self):
        """
        Capture and return the next frame.
        
        Returns:
            (success, frame) where frame is a numpy array (BGR or grayscale)
        """
        try:
                                                                
                                           
            frame = np.random.randint(0, 256, (1200, 1920, 3), dtype=np.uint8)
            self.frame_counter += 1
            return True, frame
        except Exception as e:
            print(f"Error in custom read: {e}")
            return False, np.array([])
    
    def release(self):
        """Clean up resources."""
        print("Custom camera source released")
    
    def configure(self, **kwargs):
        """Apply any custom settings."""
        self.config.update(kwargs)
        print(f"Custom camera configured: {self.config}")

                               
from routers.ws import set_camera_source

custom_source = MyCustomCameraSource()
custom_source.configure(resolution="4K", fps=60)
set_camera_source(custom_source)


                                                                              
                                           
                                             
from PySpinManager import PySpinManager
from PySpinCameraSource import PySpinMultiCameraSource
from routers.ws import set_camera_source

manager = PySpinManager()

                                                    
multi_source = PySpinMultiCameraSource(manager, camera_indices=[0, 1])

                               
multi_source.configure(
    fps=20,
    software_trigger=True
)

                                                               
                                                                        
                                                


                                                                              
                                    
                                                                              

                                        

from fastapi import FastAPI
from routers import ws
from OpenCVCameraSource import OpenCVCameraSource

app = FastAPI()

                                          
@app.on_event("startup")
async def startup_event():
                                
    camera_source = OpenCVCameraSource(0)
    camera_source.configure(fps=20, width=1920, height=1200)
    
                                      
    ws.set_camera_source(camera_source)
    
    print("Camera source initialized and set")

@app.on_event("shutdown")
async def shutdown_event():
                                          
                                                      
    pass

                              
app.include_router(ws.router)


                                                                              
                       
                                                                              

                                                           
                                   
                
                          
                                                                 

                                                                       
                                                

                                           
                                            
                                 
                                        
                                            

                                                                   
                                                          
                                                       

                                                        
                                                 


                                                                              
                 
                                                                              

                                      
      
                                                                                
                                                                                 

                           
      
         
                                                              
                                           
                                                              
         
                                                      
                                           
                                                 

                                                   
      
                                                          
                                               
                                                      

                            
      
                                    
                                    
                                               


                                                                              
                             
                                                                              

                                           
                          
                                             
                                                            

          
  
                                       
                            
  
                                       
                                    
                                                           
      
                     
                                       
                            
      
                        
                             
      
                                    
                             
                                                


