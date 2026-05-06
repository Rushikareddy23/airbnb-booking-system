// availability_service: a small Go (Gin) microservice that answers
// "is listing X available between date A and date B?" by checking the
// shared Postgres bookings table.
//
// Lives alongside the Django monolith and is called by the Django
// BookingService for high-throughput availability checks. Falls back
// to direct Django ORM if this service is unavailable.

package main

import (
	"context"
	"log"
	"net/http"
	"os"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5/pgxpool"
)

type Server struct {
	DB *pgxpool.Pool
}

type AvailabilityResponse struct {
	ListingID int    `json:"listing_id"`
	CheckIn   string `json:"check_in"`
	CheckOut  string `json:"check_out"`
	Available bool   `json:"available"`
	Conflicts int    `json:"conflicts"`
}

func main() {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://postgres:postgres@localhost:5432/airbnb?sslmode=disable"
	}

	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	pool, err := pgxpool.New(ctx, dsn)
	if err != nil {
		log.Fatalf("failed to connect to postgres: %v", err)
	}
	defer pool.Close()

	srv := &Server{DB: pool}

	r := gin.Default()
	r.GET("/health", func(c *gin.Context) { c.JSON(200, gin.H{"status": "ok"}) })
	r.GET("/availability", srv.handleAvailability)

	port := os.Getenv("PORT")
	if port == "" {
		port = "8081"
	}
	log.Printf("availability_service listening on :%s", port)
	if err := r.Run(":" + port); err != nil {
		log.Fatalf("server failed: %v", err)
	}
}

func (s *Server) handleAvailability(c *gin.Context) {
	listingID := c.Query("listing_id")
	checkIn := c.Query("check_in")
	checkOut := c.Query("check_out")

	if listingID == "" || checkIn == "" || checkOut == "" {
		c.JSON(http.StatusBadRequest, gin.H{"error": "listing_id, check_in, check_out are required"})
		return
	}

	const q = `
		SELECT COUNT(*)
		FROM bookings_booking
		WHERE listing_id = $1
		  AND status IN ('pending', 'confirmed')
		  AND check_in < $3::date
		  AND check_out > $2::date
	`
	var conflicts int
	ctx, cancel := context.WithTimeout(c.Request.Context(), 1500*time.Millisecond)
	defer cancel()
	if err := s.DB.QueryRow(ctx, q, listingID, checkIn, checkOut).Scan(&conflicts); err != nil {
		log.Printf("query failed: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "query failed"})
		return
	}

	id := 0
	for _, ch := range listingID {
		id = id*10 + int(ch-'0')
	}
	c.JSON(http.StatusOK, AvailabilityResponse{
		ListingID: id,
		CheckIn:   checkIn,
		CheckOut:  checkOut,
		Available: conflicts == 0,
		Conflicts: conflicts,
	})
}
