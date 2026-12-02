# Recording limit: instruction trace

The active-recording limit is exactly **19,200 readings**, or **38,400 bytes**. Earlier descriptions calling this approximate are superseded by the original instruction trace below.

| Instruction address | Operation | Result |
| --- | --- | --- |
| `0x0800665C–0x0800665E` | Check recording state equals 1 | Append samples only while recording. |
| `0x0800666C` | Store a halfword at buffer + count × 2 | One two-byte sample per count. |
| `0x08006670–0x08006678` | Load, increment and save the count | Count advances after writing the sample. |
| `0x0800667E–0x0800668C` | Reduce count modulo `0x4B01` (19,201) | This modulus is not the stopping limit. |
| `0x08006692–0x0800669C` | Compare count with `0x4B00`; if not less, set state 2 | Recording stops at 19,200. The last buffer index written is 19,199. |
| `0x080100C0–0x080100CA` | Load saved count and pass it to region 2 writer | The flash writer receives the same active count. |
| `0x0800FED8` | Convert word count to byte length by shifting left one | 19,200 samples produce 38,400 stored bytes. |

The ADC handler's count pointer at `0x08006A0C` and the saver's count pointer at `0x08010320` both resolve to RAM `0x200000FE`. Their data-buffer pointers resolve to `0x200003AC`. The recording-state pointer resolves to `0x200000FC`. This connects the stop condition to the actual flash-write count, rather than inferring the limit from buffer size. Threshold, duration or manual stops can produce shorter recordings.

The pre-trigger ring wraps modulo `0xF00` (3,840). Its sample count is separate from the 19,200 active readings.

At these counts, the allocations contain:

| Allocation | Allocated bytes | Used bytes | Unused bytes | Unused, rounded |
| --- | ---: | ---: | ---: | ---: |
| Header | 4,096 | 56 | 4,040 | 99% |
| Pre-recordings | 16,384 | 7,680 | 8,704 | 53% |
| Recordings | 53,248 | 38,400 | 14,848 | 28% |
| Whole slot | 73,728 | 46,136 | 27,592 | 37% |

Sources: [original instruction listing](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/program-listing.txt), [ADC handler](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/08005940_exti0_adc_sample_handler.c), [completed-recording saver](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/0800ff54_log_save_completed_recording.c), [region writer](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/0800fe96_log_slot_write_words_by_region.c).
