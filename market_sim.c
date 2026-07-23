#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <netinet/tcp.h> 

#define PORT 9000
#define BUFFER_SIZE 256

int main() {
    int sock = 0;
    struct sockaddr_in serv_addr;
    char buffer[BUFFER_SIZE];

    // Create the TCP socket
    if ((sock = socket(AF_INET, SOCK_STREAM, 0)) < 0) {
        printf("\n Socket creation error \n");
        return -1;
    }

    // Disable Nagle's algorithm for ultra-low latency transmission
    int flag = 1;
    setsockopt(sock, IPPROTO_TCP, TCP_NODELAY, (char *) &flag, sizeof(int));

    serv_addr.sin_family = AF_INET;
    serv_addr.sin_port = htons(PORT);

    // Connect to the Python receiver
    if (inet_pton(AF_INET, "127.0.0.1", &serv_addr.sin_addr) <= 0) {
        printf("\nInvalid address/ Address not supported \n");
        return -1;
    }

    if (connect(sock, (struct sockaddr *)&serv_addr, sizeof(serv_addr)) < 0) {
        printf("\nConnection Failed. Is the Python receiver running?\n");
        return -1;
    }

    printf("Connected to Ingestion Gateway. Starting high-frequency stream...\n");

    // Open the payload file
    FILE *file = fopen("massive_market_data.csv", "r");
    if (!file) {
        printf("Could not open massive_market_data.csv!\n");
        return -1;
    }

    // Skip the CSV header line
    fgets(buffer, BUFFER_SIZE, file);

    int rows_sent = 0;
    // Stream the data
    while (fgets(buffer, BUFFER_SIZE, file)) {
        send(sock, buffer, strlen(buffer), 0);
        rows_sent++;
        
    }

    printf("Stream complete. Total ticks transmitted: %d\n", rows_sent);

    fclose(file);
    close(sock);
    return 0;
}
