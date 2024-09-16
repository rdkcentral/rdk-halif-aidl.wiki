# Validation Profiles

Example validatio profiles

Product Valudation Profile

```yaml
include IAudioDecoderManager.yaml
include IAudioSinkManager.yaml
include IVideoDecoderManager.yaml
include cdm.yaml
include IVideoSinkManager.yaml
include IAVBuffer.yaml
include IAVClockManager.yaml
include IPlaneControl.yaml
include IBoot.yaml
include IBroadcastManager.yaml
include IHdmiCec.yaml
include IDeepSleep.yaml
include IIndicator.yaml
include IPanelOutput.yaml

```

## IAudioDecoderManager.yaml

```yaml
IAudioDecoderManager:  # Component object begins
    interfaceVersion: 1         # Integer value
    IAudioDecoder:              # Resource list
      - 0:
        supportedCodecs:        # Array of codec capabilities
          - AAC_LC
          - HE_AAC
          - HE_AAC2
          - DOLBY_AC3
          - DOLBY_AC3_PLUS
          - DOLBY_AC3_PLUS_JOC
          - DOLBY_AC4
          - X_HE_AAC
        supportsSecure: true
      - 1:                   # Resource object begins
        supportedCodecs:        # Array of codec capabilities
          - AAC_LC
          - HE_AAC
          - HE_AAC2
          - DOLBY_AC3
          - DOLBY_AC3_PLUS
          - DOLBY_AC3_PLUS_JOC
          - DOLBY_AC4
          - X_HE_AAC
        supportsSecure: true
```

access rights to get this as an example

To list the supported codecs for audio decode 0, or 1

- `IAudioDecoderManager.IAudioDecoder.0.supportedCodecs`
- `IAudioDecoderManager.IAudioDecoder.1.supportedCodecs`

## IAudioSinkManager

```yaml
IAudioSinkManager:     # Component object begins
    interfaceVersion: 1         # Integer value
    platformCapabilities:
        supportsLowLatency: false
        systemMixerSampleRateHz: 48000
        systemMixerPCMFormat: S32BE
        supportsPlanarFormat: false
    IAudioSink:                 # Resource list
      - 0:                   # Resource object begins
      - 1:
```

example access

- `IAudioSinkManager.platformCapabilities.supportsLowLatency`
- `IAudioSinkManager.platformCapabilities.IAudioSink.0.blah`
- `IAudioSinkManager.platformCapabilities.IAudioSink.1.blah`

## IVideoDecoderManager

- List `IVideoDecoderManager.IVideoDecoder.0.supportedCodecs` = `MPEG,H264,H265,VP9,AV1`
- ``IVideoDecoderManager.IVideoDecoder.0.supportedCodecs.MPEG.maxFrameRate` = 60

```yaml
IVideoDecoderManager:  # Component object begins
  interfaceVersion: 1         # Integer value
  supportedOperationalModes:
    - NON_TUNNELLED
  IVideoDecoder:              # Resource list
    - 0:                   # Resource object begins
      supportedCodecs:        # Array of codec capabilities
        - MPEG:
            maxFrameRate: 60
            maxFrameWidth: 1920
            maxFrameHeight: 1080
        - H264:
            maxFrameRate: 60
            maxFrameWidth: 1920
            maxFrameHeight: 1080
        - H265:
            maxFrameRate: 60
            maxFrameWidth: 3840
            maxFrameHeight: 2160
        - VP9:
            maxFrameRate: 60
            maxFrameWidth: 3840
            maxFrameHeight: 2160
        - AV1:
            maxFrameRate: 60
            maxFrameWidth: 3840
            maxFrameHeight: 2160
      supportedDynamicRanges:
        - SDR
        - HLG
        - HDR10
        - DOLBY_VISION
      supportsSecure: true
    1:
      supportedCodecs:        # Array of codec capabilities
        - MPEG:
            maxFrameRate: 60
            maxFrameWidth: 1920
            maxFrameHeight: 1080
        - H264:
            maxFrameRate: 60
            maxFrameWidth: 1920
            maxFrameHeight: 1080
        - H265:
            maxFrameRate: 60
            maxFrameWidth: 1920
            maxFrameHeight: 1080
        - VP9:
            maxFrameRate: 60
            maxFrameWidth: 1920
            maxFrameHeight: 1080
        - AV1
            maxFrameRate: 60
            maxFrameWidth: 1920
            maxFrameHeight: 1080
      supportedDynamicRanges:
        - SDR
      supportsSecure: true
```

## IVideoSinkManager.yaml

**Assuming that `IVideoSink` is yet to be completed**

```yaml
IVideoSinkManager:     # Component object begins
  interfaceVersion: 1         # Integer value
  IVideoSink:                 # Resource list
    - 0:                   # Resource object begins
    - 1:
```

## IAVBuffer.yaml

```yaml
IAVBuffer:
  interfaceVersion: 1         # Integer value
  non-secure_heap_bytes: 16000000   # Replace 'NN' with actual values
  secure_heap_bytes: 16000000       # Replace 'NN' with actual values
```

## IAVClockManager.yaml

```yaml
IAVClockManager:       # Component object begins
  interfaceVersion: 1         # Integer value
  IAVClock:                   # Resource list
    - 0:                   # Resource object begins
    - 1:                   # Resource object begins
```

## IPlaneControl.yaml

- list `IPlaneControl.planes.0.type` = `VIDEO`

```yaml
IPlaneControl:        # Component object begins
  interfaceVersion: 1         # Integer value
  planes:                     # Resource list
    - 0:                   # Resource object begins
        type: VIDEO
        pixelFormats:
          - NATIVE
        maxWidth: 3840
        maxHeight: 2160
        frameWidth: 3840
        frameHeight: 2160
        supportedDynamicRanges:
          - SDR
          - HLG
          - HDR10
          - HDR10PLUS
          - DOLBY_VISION
        colorDepth: 12
        maxFrameRate: 60
        supportsAlpha: true
        supportsZOrder: true
        vsyncDisplayLatency: 3
    - 1:                   # Resource object begins
        type: VIDEO
        pixelFormats:
          - NATIVE
        maxWidth: 3840
        maxHeight: 2160
        frameWidth: 3840
        frameHeight: 2160
        supportedDynamicRanges:
          - SDR
        colorDepth: 10
        maxFrameRate: 60
        supportsAlpha: true
        supportsZOrder: true
        vsyncDisplayLatency: 3
    - 2:                   # Resource object begins
        type: GRAPHICS
        pixelFormats:
          - RGB
        maxWidth: 1920
        maxHeight: 1080
        frameWidth: 1920
        frameHeight: 1080
        supportedDynamicRanges:
          - SDR
        colorDepth: 8
        maxFrameRate: 60
        supportsAlpha: true
        supportsZOrder: false
        vsyncDisplayLatency: 1
```

## cdm.yaml


- list `cdm.resources` - will give you `PlayReady,Widevine,Fairplay`
- `cmd.resources.PlayReady.version` will give you `4.4`

```yaml
cdm:
  resources:
    - PlayReady:
        version: 4.4            # String value
    - Widevine:
        version: 16.0.0
    - Fairplay:
        version: 3.0
```

## IBoot.yaml

```yaml
IBoot:                 # Component object begins
    interfaceVersion: 1         # Integer value
    supportedBootReasons:
      - WATCHDOG
      - SOFTWARE_RESET
      - THERMAL_RESET
      - WARM_RESET
      - COLD_BOOT
      - STR_AUTH_FAILURE
    supportedResetTypes:
      - FULL_SYSTEM_RESET
```

## IBroadcastManager.yaml

```yaml
IBroadcastManager:     # Component object begins
  interfaceVersion: 1         # Integer value
```

## IHdmiCec.yaml

```yaml

IHdmiCec:              # Component object begins
    interfaceVersion: 1         # Integer value
    HAL_CEC_VERSION: 0x06

```

## IDeepSleep.yaml

```yaml
IDeepSleep:            # Component object begins
    interfaceVersion: 1         # Integer value
    supportedTriggers:
      - RCU_IR
      - RCU_BT
      - LAN
      - WLAN
      - TIMER
      - FRONT_PANEL
      - CEC
      - PRESENCE
      - VOICE
    mandatoryTriggers:
      - RCU_IR
      - RCU_BT
      - TIMER
      - FRONT_PANEL
```

## IIndicator.yaml

```yaml
IIndicator:            # Component object begins
  interfaceVersion: 1         # Integer value
  supportedStates:
    - BOOT
    - ACTIVE
    - STANDBY
    - OFF
    - WPS_CONNECTING
    - WPS_CONNECTED
    - WPS_ERROR
    - FULL_SYSTEM_RESET
    - USB_UPGRADE
    - SOFTWARE_DOWNLOAD_ERROR
```

## IPanelOutput.yaml

- list `IPanelOutput.pictureModelCapablities.Entertainment` will give you [SDR,HLG,HDR10,DOLBY_VISION]
- list `IPanelOutput.pictureModelCapablities.Entertainment.supportedAVSources` will give you [ IP, TUNER, HDMI_1, HDMI_2, HDMI_3, COMPOSITE_1]


```yaml
IPanelOutput:          # Component object begins
  interfaceVersion: 1         # Integer value
  panelType:
  frameRateMatchingSupported: true
  fadeDisplaySupported: true
  supportedPQParameters:
    - BRIGHTNESS
    - CONTRAST
    - SHARPNESS
    - SATURATION
    - HUE
    - MANUAL_BACKLIGHT
    - GAMMA
    - COLOR_TEMPERATURE
    - DIMMING_MODE
    - DIMMING_LEVEL
    - LOW_LATENCY_STATE
    - SATURATION_RED
    - SATURATION_BLUE
    - SATURATION_GREEN
    - SATURATION_YELLOW
    - SATURATION_CYAN
    - SATURATION_MAGENTA
    - HUE_RED
    - HUE_BLUE
    - HUE_GREEN
    - HUE_YELLOW
    - HUE_CYAN
    - HUE_MAGENTA
    - LUMA_RED
    - LUMA_BLUE
    - LUMA_GREEN
    - LUMA_YELLOW
    - LUMA_CYAN
    - LUMA_MAGENTA
    - MEMC
    - DYNAMIC_CONTRAST_LEVEL
    - LOCAL_CONTRAST_LEVEL
    - LOCAL_DIMMING_ZONES_X
    - LOCAL_DIMMING_ZONES_Y
    - AI_PQ_ENGINE
    - AMBIENT_LIGHT_SENSOR_CONTROL
  supportedRefreshRatesHz:
    - 48
    - 49
    - 50
    - 51
    - 52
    - 53
    - 54
    - 55
    - 56
    - 57
    - 58
    - 59
    - 60
  pictureModeCapabilities:
    - Entertainment:
        - SDR:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
              - COMPOSITE_1
        - HLG:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - HDR10:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - DOLBY_VISION:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
    - Dynamic:
        - SDR:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
              - COMPOSITE_1
        - HLG:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - HDR10:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - DOLBY_VISION:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
    - Dynamic2:
        - SDR:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
              - COMPOSITE_1
        - HLG:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - HDR10:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - DOLBY_VISION:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
    - Sports:
        - SDR:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
              - COMPOSITE_1
        - HLG:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - HDR10:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - DOLBY_VISION:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
    - Movie:
        - SDR:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
              - COMPOSITE_1
        - HLG:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - HDR10:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - DOLBY_VISION:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
    - Expert:
        - SDR:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
              - COMPOSITE_1
        - HLG:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - HDR10:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
        - DOLBY_VISION:
            supportedAVSources:
              - IP
              - TUNER
              - HDMI_1
              - HDMI_2
              - HDMI_3
  colorTemperatureNames:
    - Cool
    - Normal
    - Warm
```