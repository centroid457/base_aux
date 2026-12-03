
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <stdbool.h>

#include "hidapi.h"
#include "windows.h"

#define PACKETSIZE  (64)

//uint8_t inputBuffer[PACKETSIZE];
//uint8_t outputBuffer[PACKETSIZE];




void printBuffer(const uint8_t *buffer, int len)
{
    for (int i = 0; i < (len-1); i++)
    {
        printf("%02X", buffer[i]);
    }

    printf("%02X\n", buffer[len - 1]);
}


//ATORCH DL24

const uint16_t vid_value = 0x0483;
const uint16_t pid_value = 0x5750;


/*
//POWER-Z KM003
const uint16_t vid_value = 0x5FC9;
const uint16_t pid_value = 0x0063;
*/


unsigned char bytes[] =
{
    0x00, 0x55, 0x05, 0x01,     0x04, 0x0b, 0x00, 0x8c,     0xee, 0xff, // почемуто байт один перенесен в последующие нули!!!
    0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0
};

unsigned char bytes_ON[] =
{
    0x00, 0x55, 0x05, 0x01,     0x25, 0x01, 0x00, 0x00, 0x00,   0xee, 0xff,
    0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0
};

unsigned char bytes_OFF[] =
{
    0x00, 0x55, 0x05, 0x01,     0x25, 0x00, 0x00, 0x00, 0x00,   0xee, 0xff,
    0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0
};


unsigned char bytes_CC[] =
{
    0x00, 0x55, 0x05, 0x01,     0x47, 0x00, 0x00, 0x00, 0x00,   0xee, 0xff,
    0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0
};

unsigned char bytes_CP[] =
{
    0x00, 0x55, 0x05, 0x01,     0x4a, 0x00, 0x00, 0x00, 0x00,   0xee, 0xff,
    0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0
};

unsigned char bytes_CV[] =
{
    0x00, 0x55, 0x05, 0x01,     0x48, 0x00, 0x00, 0x00, 0x00,   0xee, 0xff,
    0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0
};

unsigned char bytes_CR[] =
{
    0x00, 0x55, 0x05, 0x01,     0x49, 0x00, 0x00, 0x00, 0x00,   0xee, 0xff,
    0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0
};

typedef union
{
    float f;
    struct
    {
        // Order is important.
        // Here the members of the union data structure
        // use the same memory (32 bits).
        // The ordering is taken
        // from the LSB to the MSB.
        unsigned int mantissa : 23;
        unsigned int exponent : 8;
        unsigned int sign : 1;
    } raw;
    unsigned char bytes[4];
} myfloat;

int main(int argc, char **argv)
{
    uint16_t vid = vid_value;
    uint16_t pid = pid_value;

    /* Connect to device */
    struct hid_device_info *device_info = hid_enumerate(vid, pid);

    if (device_info != NULL)
    {
        printf("Manufacter:%ls\r\n", (device_info->manufacturer_string));
        printf("Product:%ls\r\n", (device_info->product_string));
        printf("Serial number:%ls\r\n", (device_info->serial_number));
        printf("\r\n");


        hid_device *device = hid_open(device_info->vendor_id, device_info->product_id, device_info->serial_number);

        if (device != NULL)
        {
            printf("device opened!\r\n");
            unsigned char data[80];

            bytes[3] = 1;
            bytes[4] = 5;
            printf("\r\nWRITE:\r\n");
            printBuffer(bytes, sizeof(bytes));

            hid_write(device, bytes, sizeof(bytes));

            Sleep(200);


            for (uint8_t i = 1; i <= 10; i++)
            {
                bytes[3] = i;

                printf("\r\nWRITE:\r\n");
                printBuffer(bytes, sizeof(bytes));

                hid_write(device, bytes, sizeof(bytes));


                printf("READ:\r\n");
                memset(data, 0, sizeof(data));
                int len = hid_read_timeout(device, data, PACKETSIZE, 100);
                if (len > 0 && data[0]!=0)
                {
                    printBuffer(data, sizeof(bytes));
                }

                Sleep(100);
            }

            printf("--------------------------------------------------------------------------------\r\n");



//------------------CR------------------
            /*
                        printf("\r\nWRITE:\r\n");
                        printBuffer(bytes_CR, sizeof(bytes_CR));
                        hid_write(device, bytes_CR, sizeof(bytes_CR));

                        memset(data, 0, PACKETSIZE);
                        hid_read_timeout(device, data, PACKETSIZE, 2000);
                        printf("READ:\r\n");
                        printBuffer(data, PACKETSIZE);

                        Sleep(2000);
            */

//------------------CV------------------
            /*
                        printf("\r\nWRITE:\r\n");
                        printBuffer(bytes_CV, sizeof(bytes_CV));
                        hid_write(device, bytes_CV, sizeof(bytes_CV));

                        memset(data, 0, PACKETSIZE);
                        hid_read_timeout(device, data, PACKETSIZE, 2000);
                        printf("READ:\r\n");
                        printBuffer(data, PACKETSIZE);

                        Sleep(2000);
            */

//------------------CP------------------
            /*
                        printf("\r\nWRITE:\r\n");
                        printBuffer(bytes_CP, sizeof(bytes_CP));
                        hid_write(device, bytes_CP, sizeof(bytes_CP));

                        memset(data, 0, PACKETSIZE);
                        hid_read_timeout(device, data, PACKETSIZE, 2000);
                        printf("READ:\r\n");
                        printBuffer(data, PACKETSIZE);

                        Sleep(2000);
            */



            //getchar();


//------------------CC------------------
            printf("\r\n\r\n***************************SET MODE CONSTANT CURRENT***************************\r\n");

            printf("\r\nWRITE:\r\n");
            printBuffer(bytes_CC, sizeof(bytes_CC));
            hid_write(device, bytes_CC, sizeof(bytes_CC));

            memset(data, 0, PACKETSIZE);
            hid_read_timeout(device, data, PACKETSIZE, 2000);
            printf("READ:\r\n");
            printBuffer(data, PACKETSIZE);

            Sleep(500);
//

            unsigned char bytes_setUnit[] =
            {
                0x00, 0x55, 0x5, 0x1, 0x21, 0x3f, 0x80, 0x0, 0x0, 0xee, 0xff,
                0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0
            };



            printf("********************************SET TARGET VALUE********************************\r\n");
            float value = 1;
            printf("value=%f\r\n", value);
            myfloat var;
            var.f = value;
            /*
                        for (int p=0; p<4; p++)
                        {
                            printf("%.2X ", var.bytes[p]);
                        }
                        printf("\r\n");
            */
            unsigned char ba[4];
            ba[0] = var.bytes[3];
            ba[1] = var.bytes[2];
            ba[2] = var.bytes[1];
            ba[3] = var.bytes[0];

            /*
                        for (int p = 0; p < 4; p++)
                        {
                            printf("%.2X ", ba[p]);
                        }
                        printf("\r\n");
            */
            printf("\r\nWRITE:\r\n");
            memcpy((bytes_setUnit + 5), ba, sizeof(float));
            printBuffer(bytes_setUnit, sizeof(bytes_setUnit));
            hid_write(device, bytes_setUnit, sizeof(bytes_setUnit));

            memset(data, 0, PACKETSIZE);
            hid_read_timeout(device, data, PACKETSIZE, 2000);
            printf("READ:\r\n");
            printBuffer(data, PACKETSIZE);

            Sleep(500);



//------------------ON------------------
            printf("************************************TURN ON************************************\r\n");
            printf("\r\nWRITE:\r\n");
            printBuffer(bytes_ON, sizeof(bytes_ON));
            hid_write(device, bytes_ON, sizeof(bytes_ON));

            memset(data, 0, PACKETSIZE);
            hid_read_timeout(device, data, PACKETSIZE, 2000);
            printf("READ:\r\n");
            printBuffer(data, PACKETSIZE);


            unsigned char bytes_cmd5[] = {0x00, 0x55, 0x5, 0x1, 0x5, 0xb, 0x0, 0x8c, 0xee, 0xff, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0};


            //printf("\r\n\r\nDELAY");
            for (int t = 0; t < 200; t++)
            {
                //printf(".");

                //printf("\r\nWRITE:\r\n");
                //printBuffer(bytes_cmd5, sizeof(bytes_cmd5));

                hid_write(device, bytes_cmd5, sizeof(bytes_cmd5));


                //printf("READ:\r\n");
                //memset(data, 0, sizeof(data));
                int len = hid_read_timeout(device, data, PACKETSIZE, 100);
                if (len > 0)
                {
                    //printBuffer(data, sizeof(bytes));
                    printf("%d mV    %d mA    %d mW\r\n",
                           *(uint32_t*)(data+8),
                           *(uint32_t*)(data+12),
                           *(uint32_t*)(data+16)
                          );
                }

                Sleep(100);
            }
            printf("\r\n");



            /*
                        bytes[3] = 1;
                        bytes[4] = 3;

                        for (int i=0; i<10; i++)
                        {
                            printf("\r\nWRITE:\r\n");
                            printBuffer(bytes, sizeof(bytes));
                            hid_write(device, bytes, sizeof(bytes));

                            memset(data, 0, PACKETSIZE);
                            hid_read_timeout(device, data, PACKETSIZE, 2000);
                            printf("READ:\r\n");
                            printBuffer(data, PACKETSIZE);

                            Sleep(100);
                        }
            */

//------------------OFF------------------
            printf("***********************************TURN OFF************************************\r\n");
            printf("\r\nWRITE:\r\n");
            printBuffer(bytes_OFF, sizeof(bytes_OFF));
            hid_write(device, bytes_OFF, sizeof(bytes_OFF));

            memset(data, 0, PACKETSIZE);
            hid_read_timeout(device, data, PACKETSIZE, 2000);
            printf("READ:\r\n");
            printBuffer(data, PACKETSIZE);

            Sleep(100);

            /*
                        uint8_t bytes_ON[] =
                        {
                            0x00, 0x55, 0x11, 0x02, 0x32, 0x00, 0x00, 0x00,
                            0x00, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
                            0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
                            0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
                            0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
                            0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
                            0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
                            0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
                        };
                        printf("\r\nWRITE ON cmd:\r\n");
                        printBuffer(bytes_ON);
                        hid_write(device, bytes_ON, sizeof(bytes_ON));

                        Sleep(200);


                        memset(data, 0, sizeof(data));
                        hid_read_timeout(device, data, PACKETSIZE, 2000);
                        printf("READ:\r\n");
                        printBuffer(data);
            */


            Sleep(200);

            //system("pause");

            bytes[3] = 1;
            bytes[4] = 5;
            printf("\r\nWRITE:\r\n");
            printBuffer(bytes, sizeof(bytes));

            hid_write(device, bytes, sizeof(bytes));


            printf("\r\nClose USB HID device.\r\n");
            hid_close(device);
        }
        else
        {
            printf("ERROR: Could not connect to device\r\n");
        }
    }
    else
    {
        printf("NULL\n");
    }

    system("pause");

    return 0;
}
