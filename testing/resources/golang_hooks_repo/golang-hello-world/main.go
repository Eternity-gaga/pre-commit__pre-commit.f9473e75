package main


import (
	"fmt"
	"github.com/BurntSushi/toml"
)

type Config struct {
	What string
}

func main() {
	// Sample TOML data
	tomlData := `What = "Hello, World!"`

	var config Config
	if _, err := toml.Decode(tomlData, &config); err != nil {
		fmt.Println("Error decoding TOML:", err)
		return
	}

	fmt.Println("Decoded config:", config.What)
}
